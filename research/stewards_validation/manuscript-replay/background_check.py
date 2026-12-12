"""Run from the referee kit with the pinned wave directory as working directory."""
import os,sys,contextlib,io
sys.path.insert(0,os.getcwd())
from matched_curvature import run,d
from matched_difference import contrast
if not __debug__ or sys.argv[1:] not in (['baseline'],['refined']):
    raise RuntimeError('Pass baseline or refined, with assertions enabled')
for method in ('DOP853','Radau'):
    with contextlib.redirect_stdout(io.StringIO()):
        full=run(method)
        delta=contrast(method)[-1,0]
    carried=full[0,2]
    sub=full[-1,2]-carried
    print(sys.argv[1],method,'receipt %.15g carry %.15g direct %.15g subtracted %.15g'%(
        d['methods'][method]['curvature'],carried,delta,sub),flush=True)
    assert abs(delta-sub)<8e-14
    assert 4.70705e-10<delta<4.70715e-10
