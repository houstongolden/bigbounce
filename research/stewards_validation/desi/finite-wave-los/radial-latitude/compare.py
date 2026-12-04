"""Matched frozen band integrations for the complementary latitude mask."""
import csv
import hashlib
import json
from pathlib import Path
import resource
import sys
import time
from unittest.mock import patch

import numpy as np

from select_high import HERE,geometry
sys.path.insert(0,str(HERE.parent/'radial-response'))
import radial
from radial import angular
sys.path.insert(0,str(HERE.parent))
import response

def loadmesh(path,rows,sha):
    with path.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sha
    arr=np.memmap(path,dtype='<f8',mode='r',shape=(rows,4))
    return angular.Mesh(arr)

def subset_geometry(rows):
    ra,dec,z,w,fkp,block=rows.T
    red=(z>.8)&(z<2.1)
    pos,los,weight,high=geometry(ra[red],dec[red],z[red],(w*fkp)[red])
    return pos,los,weight,block[red][high]

def xband(mesh):
    totals=np.zeros((2,2,9))
    qs,ws=radial.radial_rule(4)
    for q,w in zip(qs,ws):
        with patch.object(angular,'Q',q): totals+=w*mesh.response(np.array([1.,0.,0.]))[0]
    return totals

def gate(deltas):
    ref=deltas['4xdegree17']
    spread=np.max([abs(v-ref) for v in deltas.values()],axis=0)
    ok=np.all([np.sign(v)==np.sign(ref) for v in deltas.values()],axis=0)&(spread<=.1*abs(ref))
    return dict(max_abs_shift=spread.tolist(),passes=ok.tolist())

def main():
    t=time.monotonic()
    ulo=HERE.parent/'angular-response';rlo=HERE.parent/'radial-response'
    lowmeta=json.loads((ulo/'selection.json').read_text())
    lowrad=json.loads((rlo/'results.json').read_text())
    lowang=json.loads((ulo/'results.json').read_text())
    old=json.loads((HERE.parent/'full-mask/results.json').read_text())['meshes'][2]['poles']
    lowmesh=loadmesh(ulo/'selected.f64',lowmeta['selected'],lowmeta['selection_sha256'])
    xvec=np.array([1.,0.,0.])
    lowx=lowmesh.response(xvec)[0]
    np.testing.assert_allclose(lowx,[[old[p][s] for p in ('P0','P2')] for s in ('exact','rank_one')],rtol=0,atol=2e-12)
    lowxb=xband(lowmesh);del lowmesh
    meta=json.loads((HERE/'selection.json').read_text())
    mesh=loadmesh(HERE/'selected.f64',meta['low_high_count'][1],meta['high_selection_sha256'])
    dirs,rules=angular.quadratures()
    highx=mesh.response(xvec)[0]
    highfix=sum(w*mesh.response(dirs[k])[0] for k,w in rules['degree17'].items())
    highxb=np.zeros_like(highx);highrad={};nodes=[]
    for order in (2,4):
        names=[name for n,name in radial.CONTROL if n==order]
        keys=sorted(set().union(*(rules[name] for name in names)))
        qs,ws=radial.radial_rule(order)
        for q,w in zip(qs,ws):
            with patch.object(angular,'Q',q):
                values={k:mesh.response(dirs[k]) for k in keys}
            if order==4:highxb+=w*values[(1.,0.,0.)][0]
            for name in names:
                nodal=sum(aw*values[k][0] for k,aw in rules[name].items())
                diag=sum(aw*np.array(values[k][1]) for k,aw in rules[name].items())
                key=f'{order}x{name}'
                highrad[key]=highrad.get(key,0)+w*nodal
                nodes.append(dict(rule=key,q=float(q),weight=float(w),power=nodal.tolist(),p0_diagonal=diag.tolist()))
            print(order,q,'elapsed',round(time.monotonic()-t),flush=True)
    low={k:np.array([v['exact'],v['rank']]) for k,v in lowrad['rules'].items()}
    ds={region:{k:x[1]-x[0] for k,x in pol.items()} for region,pol in [('low',low),('high',highrad)]}
    ds['high_minus_low']={k:v-ds['low'][k] for k,v in ds['high'].items()}
    gates={key:gate(v) for key,v in ds.items()}
    assert gates['low']['passes']==lowrad['passes']
    with patch.object(response,'geometry',subset_geometry):
        oracle=radial.subset(dirs,rules)
    lowfixed=np.array([lowang['rules']['degree17'][s] for s in ['exact','rank']])
    def scenarios(x,f,xb,b):
        return {k:v.tolist() for k,v in [('fixed_x',x),('fixed_isotropic',f),('band_x',xb),('band_isotropic',b)]}
    result=dict(selection=meta,band=lowrad['band'],white_power=lowrad['white_power'],
        scenarios={'low':scenarios(lowx,lowfixed,lowxb,low['4xdegree17']),
                   'high':scenarios(highx,highfix,highxb,highrad['4xdegree17'])},
        high_nodes=nodes,high_rules={k:v.tolist() for k,v in highrad.items()},gates=gates,oracle=oracle,
        elapsed_seconds=time.monotonic()-t,peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    (HERE/'results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    rows=[]
    for key,H in highrad.items():
        for i,pole in enumerate(['P0','P2']):
            for j in range(9):
                rows.append(dict(rule=key,pole=pole,shell=j+1,k_lo_h_Mpc=.002*(j+1),k_hi_h_Mpc=.002*(j+2),
                    low_exact=low[key][0,i,j],low_rank=low[key][1,i,j],high_exact=H[0,i,j],high_rank=H[1,i,j],
                    **{k:d[key][i,j] for k,d in ds.items()},
                    **{k+'_passes':v['passes'][i][j] for k,v in gates.items()}))
    with (HERE/'paired.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');writer.writeheader();writer.writerows(rows)

if __name__=='__main__':main()
