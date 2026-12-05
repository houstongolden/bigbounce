"""Integrate Eq. 131 over the physical triangle; small external k included."""
import json
import numpy as np
from scipy.special import roots_legendre
from integrate import AS, clock


def intervals(nodes, weights, lo, hi):
    length=np.log(hi/lo)
    values=lo*np.exp((nodes+1)*length/2)
    return values,weights*length*values/2


def integrate_energy(g,angular,radial):
    nodes,weights=roots_legendre(angular)
    rnodes,rweights=roots_legendre(radial)
    # Rows: below/above scalar cutoff. Columns: direct, both printed, both source.
    # Third axis: coefficients of c_s^-4, c_s^-6, c_s^-8, respectively.
    result=np.zeros((2,3,3))
    for left,right in [(1/g,.5),(.5,1.)]:
        vset,vweights=intervals(nodes,weights,left,right)
        for v,vweight in zip(vset,vweights):
            splits=[v,1-v,1.] if v<.5 else [v,1.]
            for wlo,whi in zip(splits,splits[1:]):
                w,ww=intervals(nodes,weights,wlo,whi)
                # R=r². Finite internal scalar band and true triangle inequality.
                d=w-v; s=w+v
                lower=d*d; upper=s*s
                for band,(lo,hi) in enumerate([(lower,np.minimum(upper,1)),(np.maximum(lower,1),upper)]):
                    keep=hi>lo
                    if not keep.any():
                        continue
                    R,dR=intervals(rnodes,rweights,lo[keep,None],hi[keep,None])
                    D=d[keep,None]; S=s[keep,None]; W=w[keep,None]
                    a=(1-S*D/R)/2
                    measure=(S*S-R)*(R-D*D)/(4*v*v*W*W)
                    scalar=vweight*ww[keep,None]*np.abs(clock(2*S,g))**2*AS**2/3
                    wt=scalar*dR*measure
                    inv=1/v**2+1/W**2
                    p0=5.25*a; q0=-5.25*(1-a)
                    p2=2.25*a*(R+v*v)*inv
                    q2=-2.25*(1-a)*(R+W*W)*inv
                    s0=-5.25*(1-2*a)
                    s2=2.25*(1-2*a)*(R-v*v-W*W)*inv/2
                    for j,(co0,co2) in enumerate([(p0,p2),(q0,q2),(p0+q0,p2+q2),(s0,s2)]):
                        weight=wt if j<2 else wt/2
                        index=max(0,j-1)
                        result[band,index]+=np.array([np.sum(weight*co0**2),np.sum(weight*2*co0*co2),np.sum(weight*co2**2)])
    return result


def run():
    configs=[(32,20),(64,20),(64,40),(128,40),(128,80),(192,80)]
    polys=[integrate_energy(1e4,*c) for c in configs]
    rows=[]
    for cs in [1.,.1,.002]:
        powers=cs**(-np.array([4.,6.,8.]))
        vals=[a@powers for a in polys]
        rows.append(dict(cs=cs,below=vals[-1][0].tolist(),above=vals[-1][1].tolist(),
                         full=vals[-1].sum(axis=0).tolist(),
                         max_rel_change_by_refinement=[float(np.max(abs(b/a-1))) for a,b in zip(vals,vals[1:])]))
    return dict(g=10000,As=AS,orders=configs,sound_speed_powers=[-4,-6,-8],
                coefficients=polys[-1].tolist(),cases=rows)


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
