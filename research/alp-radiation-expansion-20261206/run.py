"""Replay the coupled homogeneous ALP scan with photon and neutrino radiation."""
import argparse
from functools import partial
import importlib.util
import math
import multiprocessing as mp
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "alp-coupled-expansion-20261206/run.py"
spec = importlib.util.spec_from_file_location("coupled_baseline", SOURCE)
coupled = importlib.util.module_from_spec(spec)
spec.loader.exec_module(coupled)
ALP, CUT = coupled.ALP, coupled.CUT

# The fixed scan's H_ref label is 67.36 km/s/Mpc. Use photons plus massless
# effective neutrino radiation, with no massive-neutrino matter correction.
T_CMB = 2.72548
N_EFF = 3.046
H_REF_KMS_MPC = 67.36
C_LIGHT = 299792458.
G_NEWTON = 6.67430e-11
PLANCK_HBAR = 6.62607015e-34/(2*math.pi)
BOLTZMANN = 1.380649e-23
MPC_METRE = 3.085677581491367e22
H_SI = H_REF_KMS_MPC*1000/MPC_METRE
CRITICAL_SI = 3*H_SI**2*C_LIGHT**2/(8*math.pi*G_NEWTON)
PHOTON_SI = math.pi**2*(BOLTZMANN*T_CMB)**4/(15*PLANCK_HBAR**3*C_LIGHT**3)
RADIATION = PHOTON_SI/CRITICAL_SI*(1+(7/8)*(4/11)**(4/3)*N_EFF)
VACUUM = coupled.VACUUM-RADIATION

def task(pair):
    return coupled.trajectory(pair, vacuum=VACUUM, radiation=RADIATION)

def target(pair):
    return coupled.match_h0(pair, radiation=RADIATION)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for item in ("fixed","no_radiation","output"):
        parser.add_argument(item,type=Path)
    parser.add_argument("--workers",type=int,default=6)
    args=parser.parse_args()
    with np.load(args.fixed) as f, np.load(args.no_radiation) as c:
        pairs=np.column_stack((f["angle"],f["log_mass"]))
        previous=c["coupled"]
        coefficient=f["coupling"]
    assert len(pairs)==len(previous)==100000
    beta=np.degrees(ALP.ALPHA_EM*coefficient*previous[:,0]/(4*np.pi))
    targets=np.flatnonzero((previous[:,3]<CUT)&(abs(beta-.277)<.057))
    assert len(targets)==59
    results=[]
    with mp.get_context("fork").Pool(args.workers) as pool:
        for start in range(0,len(pairs),5000):
            results.extend(pool.map(task,pairs[start:start+5000],chunksize=32))
            print(f"{len(results)} radiation trajectories complete",flush=True)
        matched=pool.map(target,pairs[targets],chunksize=2)
    rows=np.asarray(results)
    refine=np.where((rows[:,2]<CUT)&(rows[:,3]>=CUT))[0]
    for i in refine:
        rows[i]=coupled.trajectory(pairs[i],vacuum=VACUUM,radiation=RADIATION,rtol=1e-10,max_step=.005)
    print(f"{len(refine)} borderline intervals tightened",flush=True)
    np.savez_compressed(args.output, radiation=rows, targets=targets,
                        matched=np.asarray([m[1] for m in matched]),
                        matched_vacuum=np.asarray([m[0] for m in matched]))

if __name__=="__main__":
    main()
