"""Rebuild the constrained axial background before the early matching test."""
from pathlib import Path
import os
import runpy
import shutil
import subprocess
import sys
import tempfile


def sample(method,factor,mode):
    import numpy as np
    from scipy.integrate import solve_ivp
    sys.path.insert(0,os.getcwd())
    import paper_check as pc
    import regular_axial as ra
    import axial_dhost as ad
    def accurate(*args,**kw):
        kw.update(method=method,rtol=3e-14 if method=='DOP853' else 2e-12,
                  atol=1e-20,max_step=.0005)
        return solve_ivp(*args,**kw)
    ad.solve_ivp = ra.solve_ivp = accurate
    s = 1.7725104203235656e-6*factor
    pc.sol,pc.axis = ra.background(s,5e-13)
    d = pc.d
    pc.flow,pc.local = pc.feedback_equations(pc.sol,pc.axis,d['fixed_hubble_unit'],
                                             d['fixed_momentum_unit'],d['fixed_k'])
    H,y,s0,*_ = pc.sol(0.)
    assert s0==s and H==0 and ad.rhs(0.,H,y,s0)[0]>0
    residual = []
    for phi in np.linspace(-.16,.16,321):
        h,v,sigma,*_ = pc.sol(phi)
        assert v>0
        residual.append(abs(3*(h*h-sigma*sigma)-ad.density(phi,h,v)))
    from fourth_flow import stage
    early = d['early_phi']
    D,B,C,_,F,_,q,unit,_ = stage(early,np.zeros(14))[1]
    omega = np.sqrt(F*q)
    J = 1+(D-B)*D/C
    # Fundamental direction in (A,v/omega), independent of the rotation origin.
    direction = np.arctan2(-(9*J/4+2*D*D/C),4.5*omega*D/C)%np.pi
    origin = np.arctan2(-.46656965309535636*unit/omega,.8192279148168076)
    print('background',method,factor,s,y,max(residual),direction,origin,
          27*J/8+6*D*D/C,unit/omega,flush=True)
    os.environ.update(SEVENTH_MODE=method+','+mode,FORWARD_CONTROLS='seventh',
                      DIFF_GRID='16' if method=='DOP853' else '32')
    os.environ['SHEAR_FACTOR'] = str(factor)
    runner = Path(__file__).with_name('quintic.py')
    sys.argv = [str(runner),'refined','pullback']
    runpy.run_path(str(runner),run_name='__main__')


if __name__=='__main__':
    assert __debug__
    if sys.argv[1]=='sample':
        sample(sys.argv[2],float(sys.argv[3]),sys.argv[4])
    else:
        mode = sys.argv[3] if len(sys.argv)>3 else 'exceptional'
        assert mode in ('exceptional','propagate','window','rival','full-rival','fifth','precision')
        root = Path(sys.argv[1]).resolve()
        cwd = root/'frozen/e97a5ee4ccb70d3f9ec96777b2852219bd77484f/research/stewards_validation/cubic-clock-persistence'
        with tempfile.TemporaryDirectory(dir=sys.argv[2]) as tmp:
            folder = Path(tmp).resolve()
            shutil.copyfile(root/'quintic.py',folder/'quintic.py')
            for src,dst in [('forward_data','early_paths'),('phase_family','phase_family'),('seventh','seventh')]:
                shutil.copyfile(Path(__file__).with_name(src+'.py'),folder/(dst+'.py'))
            if mode in ('propagate','window'):
                shutil.copyfile(Path(__file__).with_name('propagate.py'),folder/'propagate.py')
            if mode=='window':
                shutil.copyfile(Path(__file__).with_name('transport_window.py'),folder/'transport_window.py')
            if mode=='precision':
                shutil.copyfile(Path(__file__).with_name('channel_precision.py'),folder/'channel_precision.py')
            if mode in ('fifth','precision'):
                for name in ('fifth_channel.py','transport-window.txt'):
                    shutil.copyfile(Path(__file__).with_name(name),folder/name)
            if mode=='rival':
                for name in ('rival.py','transport-window.txt'):
                    shutil.copyfile(Path(__file__).with_name(name),folder/name)
            if mode=='full-rival':
                for name in ('rival.py','rival_frozen.txt'):
                    shutil.copyfile(Path(__file__).with_name(name),folder/name)
            for method in ('DOP853','Radau'):
                factors = (1.,0.,-1.,.5,1.5,2.)
                if mode in ('propagate','window','rival','fifth','precision'):
                    factors += (1.05,1.1)
                if mode=='full-rival':
                    factors = (1.,)
                for factor in factors:
                    subprocess.run([sys.executable,'-B',folder/'phase_family.py','sample',method,str(factor),mode],
                                   cwd=cwd,check=True)
