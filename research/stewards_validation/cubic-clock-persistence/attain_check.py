"""Direct center check with an entry row computed by shooting basis data."""
from entry_probe import solve_ivp, rhs, bg, initial, data, R, acb_mat, elapsed


def entry(values, method):
    # Cubic tensor data have no effect on the clock displacement.
    x = data[:6]+[float(R(values[i]).real) for i in (2,3,6)]
    sol = solve_ivp(rhs,(0,-.16),x,method=method,rtol=1e-11,atol=1e-19)
    assert sol.success and sol.t[-1] == -.16
    return R(float(sol.y[-1,-1]))


for method in ('DOP853','Radau'):
    def evaluate(values):
        return elapsed.column(bg,values)[:4]+[entry(values,method)]

    base = evaluate(initial)
    columns = []
    for i,step in enumerate(('0.1','1e-5','0.01','1e-5','1e-6'),2):
        x = initial.copy()
        x[i] = R(step)
        columns.append([(z-b)/x[i] for z,b in zip(evaluate(x),base,strict=True)])
    fit = acb_mat(columns).transpose().solve(acb_mat([[-b] for b in base]))
    fitted = initial[:2]+[fit[i,0] for i in range(5)]
    out = elapsed.column(bg,fitted)
    mismatch = entry(fitted,method)
    assert all(abs(x)<R('1e-45').real for x in out[:4])
    print(method,'entry residual',mismatch.real.str(6),'c4',out[4].real.str(12))
    assert abs(mismatch) < R('1e-7').real
    assert R('2.17484e-9').real < out[4].real < R('2.17523e-9').real
