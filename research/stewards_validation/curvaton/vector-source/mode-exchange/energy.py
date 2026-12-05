"""Integrate Eq. 131 including the triangle-supported tail to twice the scalar cutoff."""
import json
from pathlib import Path
import numpy as np
from exchange import quadrature, spectra

def integrated(g, radial, internal):
    # The two soft-leg corners become narrow near r=1 at large g.
    cuts = {0., 1/g, 0.1, 0.5, 1., 1.5, 2.}
    gap = 1/g
    while gap<0.5:
        cuts.update((1-gap,1+gap))
        gap*=4
    cuts=sorted(cuts)
    nodes,weights=quadrature(radial)
    energy=np.zeros((2,2))
    for a,b in zip(cuts,cuts[1:]):
        r=a+(b-a)*(nodes+1)/2
        powers=np.array([spectra(float(t),g,internal) for t in r])
        energy[int(a>=1)]+=((weights*r) @ powers)*(b-a)/12
    return energy

if __name__=='__main__':
    rows=[]
    for g in (128,10000):
        estimates=[]
        for radial,internal in [(8,32),(12,64),(18,96)]:
            parts=integrated(g,radial,internal)
            estimates.append(dict(radial=radial,internal=internal,parts=parts.tolist()))
        full=parts.sum(axis=0)
        differences=np.max(abs(np.array(estimates[-2]['parts'])/parts-1),axis=0)
        assert max(differences)<0.005
        row=dict(g=g,unit_sound_speed_total=full.tolist(),pair_ratio=full[1]/full[0],
                 tail_fraction=(parts[1]/full).tolist(),cutoff_below=parts[0].tolist(),
                 at_cs_0_002=(full/0.002**4).tolist(),
                 cs_at_unit_fraction=full**0.25,refinement_relative=differences.tolist(),
                 orders=estimates)
        row['cs_at_unit_fraction']=row['cs_at_unit_fraction'].tolist()
        rows.append(row)
        print(g,full, row['pair_ratio'],row['tail_fraction'],row['at_cs_0_002'],differences,flush=True)
    Path(__file__).with_name('energy.json').write_text(json.dumps(rows,indent=2)+'\n')
