"""Run independent CLASS binary and compare public linear spectra with the fit's CAMB setup."""
import argparse
import json
import os
import re
from pathlib import Path
import subprocess
import sys

import numpy as np
from scipy.interpolate import PchipInterpolator
import camb

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]/'desi_png_reproduction'))
import camb_transfer as ct


def run_class(executable, scratch, label, precision):
    work = scratch/label
    work.mkdir(parents=True,exist_ok=True)
    ini = work/'parameters.ini'
    ini.write_text((HERE/'cosmology.ini').read_text()+precision+'\nroot = '+str(work/'run_')+'\noverwrite_root = yes\n')
    proc = subprocess.run([executable,ini],text=True,capture_output=True,
                          env={**os.environ,'OMP_NUM_THREADS':'1'},check=True)
    (work/'class.log').write_text(proc.stdout+proc.stderr)
    table = {}
    for file in sorted(work.glob('run_*_pk.dat')):
        with file.open() as stream:
            first = stream.readline()
        redshift = float(re.search(r'z\s*=\s*([0-9.eE+-]+)',first)[1])
        k,pk = np.loadtxt(file,unpack=True)
        tk_file = file.with_name(file.name.replace('_pk.dat','_tk.dat'))
        header = next(line for line in tk_file.read_text().splitlines() if '1:k (h/Mpc)' in line)
        column = int(re.search(r'(\d+):d_m\s',header)[1])-1
        kt,dm = np.loadtxt(tk_file,usecols=(0,column),unpack=True)
        np.testing.assert_allclose(k,kt,rtol=1e-10)
        # CLASS's native d_m is negative for its initial curvature convention;
        # translating to CAMB's density sign gives -5*d_m/3 for primordial Phi.
        primordial = (9/25)*(2*np.pi**2/k**3)*ct.A_S*((ct.H0/100)*k/.05)**(ct.NS-1)
        native = -5*dm/3
        assert np.all(native>0)
        residual = float(np.max(abs(native/np.sqrt(pk/primordial)-1)))
        assert residual<2e-6
        table[redshift] = (k,pk,residual)
    assert set(table)=={0.,1.491}
    return table


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('class_binary',type=Path)
    parser.add_argument('scratch',type=Path)
    args = parser.parse_args()
    k = np.array([.0001,.001,.002,.0031595919060049497,.005,.01,.019,.05,.1,.195])
    standard = run_class(args.class_binary.resolve(),args.scratch.resolve(),'standard',
                         'k_per_decade_for_pk = 80\n')
    fine = run_class(args.class_binary.resolve(),args.scratch.resolve(),'fine',
                     'k_per_decade_for_pk = 160\nperturbations_sampling_stepsize = 0.05\ntol_perturbations_integration = 1e-7\n')
    h = ct.H0/100
    phi = (9/25)*(2*np.pi**2/k**3)*ct.A_S*(h*k/.05)**(ct.NS-1)
    cambpk = ct._RESULTS.get_matter_power_interpolator(nonlinear=False,hubble_units=True,k_hunit=True)
    out = {}
    for z in [0.,1.491]:
        def transfer(table):
            kg,pg,_ = table[z]
            assert kg[0]<k.min()<k.max()<kg[-1] and np.all(pg>0)
            return np.sqrt(np.exp(PchipInterpolator(np.log(kg),np.log(pg))(np.log(k)))/phi)
        mc = np.sqrt(cambpk.P(z,k)/phi)
        ms,mf = transfer(standard),transfer(fine)
        ratio = mf/mc-1
        # Positive branch; check a 0.5% agreement target, fixed before the runs.
        assert np.max(abs(ratio))<.005
        out[str(z)] = [dict(k_h_Mpc=ki,class_refined=fi,camb=ci,class_over_camb_minus_one=ri,
                            class_standard_over_refined_minus_one=si/fi-1)
                       for ki,fi,ci,ri,si in zip(k,mf,mc,ratio,ms)]
    result = dict(class_tag='v3.4.4',class_commit='3ad9caf3f9425cc7d6e17298e82c5b7b61f7bee3',
                  camb_version=camb.__version__,h=h,redshift_results=out,
                  class_native_source_max_relative_error={str(z):v[2] for z,v in fine.items()})
    (HERE/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    for z,rows in out.items():
        print(z,max(abs(r['class_over_camb_minus_one']) for r in rows),
              max(abs(r['class_standard_over_refined_minus_one']) for r in rows))


if __name__=='__main__':
    main()
