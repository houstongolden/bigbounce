"""Compose full-state shots using independently selected incoming basis steps."""
from paper_check import solve_ivp,augmented,d,sol,local,rhs,np

def shot(inputs,method):
    state = [0.8192279148168076,-0.46656965309535636]+[0.]*13
    state[6:8],state[12:14] = inputs[:2],inputs[2:]
    ans = solve_ivp(augmented,(d['early_phi'],d['exit_phi']),state,method=method,
                    rtol=1e-11,atol=1e-16,t_eval=[0,d['exit_phi']])
    assert ans.success
    signals = []
    for t,x in zip(ans.t,ans.y.T,strict=True):
        H,y,s,*_ = sol(t)
        _,_,_,_,_,A,v,_,(Z,alpha,_),*_ = local(t,x[:14])
        field = 9*x[12]+2*A*Z
        tilt = 4.5*v+(2*(H-s)-2.25*(H+2*s))*A
        signals.extend([field,field+y*alpha*tilt/rhs(t,H,y,s)[1],field+x[-1]*tilt])
    return np.array(signals)


if __name__ == '__main__':
    from pathlib import Path
    import json
    table = json.loads(Path('response-output.txt').read_text().splitlines()[-1])
    rows = np.array([[[float(x.strip('[]').split()[0]) for x in r] for r in block] for block in table])
    for method in ('DOP853','Radau'):
        for name,inputs in [
            ('mixed',[.007,-.013,.0004,-.0008]),
            ('exit',[-.0357524671719,.0777944991647,.00631423680435,0]),
            ('joint',[-.035752467313263825,.07779449907901278,.006509123784252595,-.03333460030458246])]:
            values = shot(inputs,method)
            predicted = rows@np.array([1,*inputs])
            predicted[:,1:] += predicted[:,0:1]
            error = max(abs(values-predicted.ravel()))
            print(method,name,'worst error',float(error),'largest exit',float(max(abs(values[3:]))),flush=True)
            assert error<1e-10
