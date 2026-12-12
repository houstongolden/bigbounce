"""Early-only anisotropic data tests on the 0aca88fc numerical kit."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import numpy as np
from scipy.integrate import solve_ivp


def check(shoot, rhs, read, geometry, early, cut, end):
    from __main__ import impose, match, stage, slopes, local, sol, d
    _,_,K,F,*_ = local(early,np.zeros(14))
    scale = K*np.sqrt(F)*np.exp(3*sol(early)[4])/d['fixed_momentum_unit']

    def lower(x):
        args,_ = stage(early,x)
        P,L,_,_,_,_,_,_,_,_,alpha,xi,Z,zd = args[:14]
        return np.array([-2*alpha,2*(zd-P*alpha)-xi-L*alpha])

    def initial(theta,second,fourth,warp=0.,fraction=0.):
        c,s = np.cos(theta),np.sin(theta)
        a,p = .8192279148168076,-.46656965309535636
        ref = np.r_[a*c-p*s/scale,p*c+a*s*scale,np.zeros(18)]
        x = ref.copy()
        if second:
            i = 0 if second=='kinetic' else 1
            trial = ref.copy()
            trial[7] = 1.
            gain = slopes(early,x)
            np.testing.assert_allclose(lower(trial)-lower(ref),gain,rtol=1e-11,atol=0)
            x[7] = -lower(ref)[i]/gain[i]
            assert abs(lower(x)[i])<1e-16
            x[:14] = match(early,ref[:14],x[:14])
        if fourth:
            impose(early,x,np.zeros(3),fourth)
            x[14] = warp
            x[15] = fraction*x[7]
            x[18] += (read(early,ref)[2]-read(early,x)[2])/9
            _,params = stage(early,x)
            x[19] += (read(early,ref)[3]-read(early,x)[3])*np.sqrt(params[4]*params[6])/(3*params[7])
        assert x[6]==0 and x[16]==0
        np.testing.assert_allclose(read(early,x),read(early,ref),rtol=0,atol=1e-13)
        return x

    import os
    if os.environ['FORWARD_CONTROLS']=='seventh':
        from seventh import experiment
        experiment(initial,early,cut,end,rhs,read)
        return
    if os.environ['FORWARD_CONTROLS']=='heldout':
        from heldout import validate
        validate(initial,early,cut,end,rhs,read)
        return
    if os.environ['FORWARD_CONTROLS'] in ('free','cancel','scan','refine'):
        from free_response import test, cancel
        if os.environ['FORWARD_CONTROLS'] in ('scan','refine'):
            from free_response import scan
            scan(initial,early,cut,end,rhs,read,os.environ['FORWARD_CONTROLS']=='refine')
        elif os.environ['FORWARD_CONTROLS']=='cancel':
            cancel(initial, early, cut, end, rhs, read)
        else:
            test(initial,early,end,rhs,read)
        return
    controls = os.environ['FORWARD_CONTROLS']=='1'
    for method in ['DOP853','Radau']:
        nodes = np.arange(6)*np.pi/6
        probes = [.6128801228754006, 0., .19, 1.43, 2.47]
        if controls:
            nodes = [.04,.57,.598,.65,1.60,2.30,2.46]
            probes = [1.99]
        for theta in (nodes if method=='DOP853' else probes):
            for second,fourth in [(None,None),('kinetic','kinetic'),('kinetic','expansion'),
                                  ('expansion','kinetic'),('expansion','expansion')]:
                x = initial(theta,second,fourth)
                result = solve_ivp(rhs,(early,end),x,method=method,rtol=2e-11,atol=2e-19)
                assert result.success
                output = read(end,result.y[:,-1])
                if second is None:
                    base = output
                    print(method,theta,'base',*output,flush=True)
                    continue
                delta = output-base
                g = np.linalg.norm(delta[:2])
                print(method,theta,second,fourth,x[7],x[17],g,delta[:2]@delta[2:]/g,*output,flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    root = Path(sys.argv[1]).resolve()
    cwd = root/'frozen/e97a5ee4ccb70d3f9ec96777b2852219bd77484f/research/stewards_validation/cubic-clock-persistence'
    with tempfile.TemporaryDirectory(dir=sys.argv[2]) as tmp:
        runner = Path(tmp).resolve()/'quintic.py'
        shutil.copyfile(root/'quintic.py',runner)
        shutil.copyfile(__file__,runner.with_name('early_paths.py'))
        import os
        if sys.argv[3:4]==['seventh']:
            shutil.copyfile(Path(__file__).with_name('seventh.py'),runner.with_name('seventh.py'))
            shutil.copyfile(Path(__file__).with_name('cancellation.txt'),runner.with_name('cancellation.txt'))
            if {'physical','shear'} & set(sys.argv[4:]):
                shutil.copyfile(Path(__file__).with_name('sixth_match.py'),runner.with_name('sixth_match.py'))
            if 'hold' in sys.argv[4:]:
                shutil.copyfile(Path(__file__).with_name('modes-fits.txt'),runner.with_name('modes-fits.txt'))
            if set(sys.argv[4:]) & {'extra','hold'}:
                shutil.copyfile(Path(__file__).with_name('sixth_modes.py'),runner.with_name('sixth_modes.py'))
            os.environ['SEVENTH_MODE'] = ','.join(sys.argv[4:])
            sys.argv[3:] = ['seventh']
        if sys.argv[3:4]==['heldout']:
            shutil.copyfile(Path(__file__).with_name('heldout.py'),runner.with_name('heldout.py'))
            os.environ['TEST_PHASE_IDS'] = ','.join(sys.argv[4:])
            sys.argv[3:] = ['heldout']
        mode = {(): '0', ('controls',): '1', ('free',): 'free', ('cancel',): 'cancel', ('scan',): 'scan', ('refine',): 'refine', ('heldout',): 'heldout', ('seventh',): 'seventh'}[tuple(sys.argv[3:])]
        if mode in ('free','cancel','scan','refine'):
            shutil.copyfile(Path(__file__).with_name('free_response.py'),runner.with_name('free_response.py'))
        os.environ['FORWARD_CONTROLS'] = mode
        subprocess.run([sys.executable,'-B',runner,'refined','pullback'],cwd=cwd,check=True)
