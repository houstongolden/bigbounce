"""Vary the chosen decay inputs while keeping a flat slice within each derivative."""
import csv
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import continuous_decay as decay


def calculate(background, rate_ratio, steps, relative_step):
    decay.radiation = 1-background**2/6
    delta = background*relative_step
    values = [decay.expansion(background+j*delta, steps, 13, rate_ratio*decay.gamma)
              for j in (-2,-1,0,1,2)]
    assert max(residual for _,residual in values) < 1e-8
    a,b,c,d,e = (value for value,_ in values)
    n_s = (a-8*b+8*d-e)/(12*delta)
    n_ss = (-a+16*b-30*c+16*d-e)/(12*delta**2)
    return n_s, 1.5*background*n_s, 8/n_s**2, 5*n_ss/(6*n_s**2)


if __name__ == '__main__':
    table = csv.writer(sys.stdout,lineterminator='\n')
    table.writerow(['s_background','gamma_over_reference','N_s','r_eff','tensor_ratio_single_source','fNL_conversion'])
    for background in (.01,.02,.04):
        for ratio in (.5,1,2):
            coarse=calculate(background,ratio,2400,.003)
            fine=calculate(background,ratio,4800,.0015)
            assert all(math.isclose(x,y,rel_tol=5e-6,abs_tol=1e-7) for x,y in zip(coarse,fine))
            table.writerow([background,ratio,*[format(v,'.9g') for v in fine]])
