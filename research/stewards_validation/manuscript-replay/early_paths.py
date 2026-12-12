"""Reconstruct early states then integrate straight through the matching cut."""
import numpy as np
from scipy.integrate import solve_ivp

def check(shoot,rhs,read,geometry,early,cut,end):
    def solve(method,t,u,x,times):
        result=solve_ivp(rhs,(t,u),x,method=method,t_eval=times,rtol=2e-12,atol=2e-20)
        assert result.success and np.isfinite(result.y).all()
        return result.y.T

    def run(back,forward):
        base,reference,k=shoot(back,0.,'kinetic')
        _,_,e=shoot(back,0.,'expansion')
        np.testing.assert_array_equal(k[:17],e[:17])
        assert abs(k[17]-e[17])>1e-5
        control=solve(back,cut,early,reference,[early])[0]
        np.testing.assert_allclose(base,control,atol=1e-10,rtol=1e-10)
        carried,exit_state=solve(forward,early,end,base,[cut,end])
        C5=read(end,exit_state)
        C,U=C5[:2],C5[2:]
        print('backward',back,'forward',forward,'control',max(abs(base-control)))
        print('reference early area kinetic expansion',*geometry(early,base))
        states=[]
        slopes=[]
        for name,alt in [('kinetic',k),('expansion',e),('midpoint',(k+e)/2)]:
            state=solve(back,cut,early,alt,[early])[0]
            states.append(state)
            # Only sample the cut. No restart or projection on the forward shot.
            at_cut,final=solve(forward,early,end,state,[cut,end])
            mismatch=max(abs(read(cut,at_cut)-read(cut,carried)))
            residual=max(abs(at_cut-alt))
            M5=read(end,final)
            M,V=M5[:2],M5[2:]
            D=M-C
            Q=np.linalg.norm(D)/np.linalg.norm(C)
            slope=Q*(D@(V-U)/(D@D)-C@U/(C@C))
            slopes.append(slope)
            dC=C@U/np.linalg.norm(C)
            dM=M@V/np.linalg.norm(M)
            dgap=D@(V-U)/np.linalg.norm(D)
            np.testing.assert_allclose((dgap-Q*dC)/np.linalg.norm(C),slope,rtol=1e-11,atol=1e-13)
            print('norms',name,'C M gap and derivatives',*(format(v,'.12g') for v in
                  [np.linalg.norm(C),np.linalg.norm(M),np.linalg.norm(D),dC,dM,dgap]),flush=True)
            print(name,'roundtrip %.8g match %.8g Q %.12g slope %.12g'%(residual,mismatch,Q,slope))
            print('early Z Pz W4 P4 b P5',*(format(v,'.12g') for v in state[[6,7,16,17,18,19]]))
            print('early area kinetic expansion',*(format(v,'.12g') for v in geometry(early,state)),flush=True)
            assert residual<1e-10 and mismatch<1e-10
            np.testing.assert_allclose(Q,2.084395092,atol=2e-6,rtol=0)
        first,second,mid=states
        np.testing.assert_allclose(first[:16],second[:16],atol=1e-10,rtol=0)
        np.testing.assert_allclose(mid,(first+second)/2,atol=1e-10,rtol=0)
        np.testing.assert_allclose(slopes[:2],[-.028138009,.11531997],atol=1e-6,rtol=0)
        assert abs(slopes[2]-np.mean(slopes[:2]))<1e-6
        root=-slopes[0]/(slopes[1]-slopes[0])
        assert 0 < root < 1
        area_jump=2*(k[6]-reference[6])
        assert k[6]==e[6]==0 and abs(area_jump)>1e-7
        print('second harmonic area jump',area_jump)
        area_k,area_e=[geometry(early,x)[0] for x in (first,second)]
        assert area_e>area_k>0
        line=first+root*(second-first)
        cross,output=solve(forward,early,end,line,[cut,end])
        np.testing.assert_allclose(cross,k+root*(e-k),rtol=0,atol=1e-10)
        np.testing.assert_allclose(read(cut,cross),read(cut,carried),rtol=0,atol=1e-10)
        trial=read(end,output)
        delta=trial[:2]-C
        derivative=np.linalg.norm(delta)/np.linalg.norm(C)*(
            delta@(trial[2:]-U)/(delta@delta)-C@U/(C@C))
        assert abs(derivative)<1e-6
        area=geometry(early,line)[0]
        assert abs(area-(area_k+root*(area_e-area_k)))<1e-15
        print('interpolated zero',root,'early area',area,'direct slope',derivative,flush=True)
        return np.r_[first,second,mid,slopes,root]
    a=run('DOP853','Radau')
    b=run('Radau','DOP853')
    np.testing.assert_allclose(a[:60],b[:60],rtol=1e-7,atol=1e-11)
    np.testing.assert_allclose(a[60:],b[60:],rtol=0,atol=1e-6)
