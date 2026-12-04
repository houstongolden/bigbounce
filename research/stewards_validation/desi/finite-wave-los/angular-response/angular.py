"""Evaluate five fixed orientation rules on one staged, full mock1 geometry."""
import hashlib
import json
import resource
import sys
import time
from pathlib import Path

import numpy as np
from scipy.integrate import lebedev_rule
from scipy.spatial.distance import cdist
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'full-mask'))
from stream import BOX, PAIRS, Q, assign
from transform import COUNTS, IV, KV, NHAT, SHELL, fields, shell_mean

def quadratures():
    rules = {}
    directions = {}
    rot = Rotation.from_rotvec(.73 * np.array([1, 2, 3])/np.sqrt(14)).as_matrix()
    for order, rotate in [(7, False), (11, False), (11, True), (17, False), (17, True)]:
        xyz, weight = lebedev_rule(order)
        vectors = (rot @ xyz if rotate else xyz).T
        group = {}
        for vec, w in zip(vectors, weight):
            if vec[np.flatnonzero(abs(vec)>1e-12)[0]] < 0:
                vec = -vec
            key = tuple(vec.round(12))
            directions[key] = vec.copy()
            group[key] = group.get(key, 0.) + w/(4*np.pi)
        assert np.isclose(sum(group.values()), 1) and min(group.values()) > 0
        rules[f'degree{order}' + ('_rotated' if rotate else '')] = group
    return directions, rules

class Mesh:
    def __init__(self, sample):
        xyz = sample[:, :3]
        cells = np.ravel_multi_index((assign(xyz, 96, 0)%96).T, (96,)*3)
        order = np.argsort(cells, kind='stable')
        self.cells, self.start = np.unique(cells[order], return_index=True)
        self.pos = xyz[order]
        self.w = sample[:, 3][order]
        los = self.pos / np.linalg.norm(self.pos, axis=1)[:, None]
        self.w /= self.w.sum()
        self.weights = [self.w] + [self.w * los[:,i] * los[:,j] for i,j in PAIRS]
        self.mask = self.deposit(np.ones(len(sample)))

    def deposit(self, mark):
        grid = np.zeros((7, 96**3))
        for j, w in enumerate(self.weights):
            grid[j, self.cells] = np.add.reduceat(w * mark, self.start)
        return fields(grid, 96)

    def response(self, unit):
        phase = self.pos @ (Q * unit)
        exact = np.zeros((2, len(IV)))
        rank = np.zeros_like(exact)
        xs = rs = 0.
        for mark in (np.cos(phase), np.sin(phase)):
            mu = self.w @ mark
            A = self.deposit(mark)
            B = self.mask * mu
            residual = A - B
            exact += (residual * residual[:1].conj()).real
            rank += (A * A[:1].conj() - B * B[:1].conj()).real
            xs += np.sum((self.w*(mark-mu))**2)
            rs += np.sum(self.w**2*(mark**2-mu**2))
        return np.stack([[shell_mean(row) for row in stat] for stat in (exact,rank)]), [xs,rs]

def oracle(directions, rules):
    sys.path.insert(0, str(HERE.parent))
    from response import geometry
    pos, los, w, _ = geometry(np.load(HERE.parent/'random-strata.npy'))
    w = w / w.sum()
    # Integrating a unit-amplitude complex plane wave over the full unit sphere
    # gives sinc(q s); cosine and sine marks together give exactly its real part.
    kernel = np.sinc(Q * cdist(pos,pos) / np.pi)
    single = kernel @ w
    mean_power = w @ single
    exact = kernel-single[:,None]-single[None,:]+mean_power
    rank = kernel-mean_power
    modes = [np.flatnonzero(SHELL==j)[len(np.flatnonzero(SHELL==j))//2] for j in range(9)]
    posg = assign(pos,96,0)*BOX/96
    analytic = []
    sampled = {name:[] for name in rules}
    for m in modes:
        phase = np.exp(-1j*(posg @ KV[m]))
        f = np.stack([w, w*2.5*(3*(los@NHAT[m])**2-1)]) * phase
        pair = (f[:, :, None] * f[0].conj()).real
        analytic.append([np.sum(pair*k, axis=(1,2)) for k in (exact,rank)])
        point = {}
        for key,vec in directions.items():
            qx = pos @ (Q*vec)
            marks = np.stack([np.cos(qx),np.sin(qx)])
            A = f @ marks.T
            B = f.sum(axis=1)[:,None] * (marks@w)
            point[key] = np.stack([((A-B)*(A[:1]-B[:1]).conj()).real.sum(axis=1),
                    (A*A[:1].conj()-B*B[:1].conj()).real.sum(axis=1)])
        for name,group in rules.items():
            sampled[name].append(sum(v*point[k] for k,v in group.items()))
    ref = np.array(analytic)
    errors = {name:np.max(abs(arr-ref),axis=0).tolist() for name,arr in sampled.items()}
    return dict(sample_rows=len(w), vectors=IV[modes].tolist(), exact_j0=ref.tolist(),
                max_abs_errors_stat_by_pole=errors)

def main():
    start=time.monotonic()
    directions,rules = quadratures()
    meta=json.loads((HERE/'selection.json').read_text())
    path=HERE/'selected.f64'
    with path.open('rb') as source:
        assert hashlib.file_digest(source,'sha256').hexdigest()==meta['selection_sha256']
    sample=np.memmap(path,dtype='<f8',mode='r',shape=(meta['selected'],4))
    mesh=Mesh(sample)
    previous=json.loads((HERE.parent/'full-mask/results.json').read_text())['meshes'][2]
    published=np.array([[previous['poles'][p][s] for p in ('P0','P2')] for s in ('exact','rank_one')])
    points={}
    diagonal={}
    for i,(key,vec) in enumerate(directions.items()):
        points[key],diagonal[key]=mesh.response(vec)
        if key==(1.,0.,0.):
            xerr=float(abs(points[key]-published).max())
            assert xerr<2e-12,xerr
        if (i+1)%10==0:print('directions',i+1,'/',len(directions),'elapsed',round(time.monotonic()-start),flush=True)
    stats={}
    for name,group in rules.items():
        mean=sum(v*points[k] for k,v in group.items())
        delta=mean[1]-mean[0]
        rms=np.sqrt(sum(v*((points[k][1]-points[k][0])-delta)**2 for k,v in group.items()))
        stats[name]=dict(exact=mean[0].tolist(),rank=mean[1].tolist(),difference=delta.tolist(),
                         orientation_rms=rms.tolist(),P0_self_exact_rank=np.average(
                             [diagonal[k] for k in group],axis=0,weights=list(group.values())).tolist())
    all_d=np.array([s['difference'] for s in stats.values()])
    ref=all_d[1]
    spread=np.max(abs(all_d[:3]-ref),axis=0)
    resolved=(np.all(np.sign(all_d[:3])==np.sign(ref),axis=0)) & (spread<=.1*abs(ref))
    fine = all_d[3]
    refined_spread = np.max(abs(all_d[1:]-fine),axis=0)
    refined_gate = np.all(np.sign(all_d[1:])==np.sign(fine),axis=0) & (refined_spread<=.1*abs(fine))
    result=dict(refined_sensitivity_abs=refined_spread.tolist(),refined_resolved_10pct=refined_gate.tolist(),archive=meta,x_max_abs=xerr,requested_directions=len(directions),
                mode_counts=COUNTS.tolist(), pole_order=['P0','P2'],rules=stats,
                sensitivity_abs=spread.tolist(),resolved_10pct=resolved.tolist(),
                j0_oracle=oracle(directions,rules),wall_seconds=time.monotonic()-start,
                max_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    # Keep the reusable angle table, including weights, without keeping any catalog rows in Git.
    np.savez_compressed(HERE/'directions.npz', direction=np.array(list(directions.values())),
        weight=np.array([[group.get(key,0.) for key in directions] for group in rules.values()]),
        rules=np.array(list(rules)), response=np.array(list(points.values())),
        monopole_diagonal=np.array(list(diagonal.values())))
    (HERE/'results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')

if __name__=='__main__':
    main()
