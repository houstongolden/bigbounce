"""Page 6 from the metric action in proper time, without the field-clock solver."""
from math import exp, sqrt, radians, sin, cos, hypot
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
import sympy as s
import direction_adm as adm

# q, qdot, lapse, longitudinal shift, transverse shift
params=[adm.ell,adm.p,adm.d,adm.m,adm.b,adm.X,adm.g,adm.V,adm.F,adm.G,adm.k]
matrix=s.lambdify(params,s.hessian(adm.L+adm.gradient,
    [adm.z,adm.c,adm.u,adm.v,adm.a,adm.x,adm.r])/2,'numpy',cse=True)
seed=1.7725099365127051e-6
gamma=.003

def profiles(phi):
    def term(scale,l,r):
        a,b=exp(l*phi),exp(r*phi)
        return scale/(a+b),-scale*(l*a+r*b)/(a+b)**2
    return (*term(2.2,-sqrt(200),sqrt(50)),*term(-2e-8,-sqrt(20),100*sqrt(20)))

def background(t,state):
    phi,y,H,N,S=state
    shear=seed*exp(-3*N)
    g,gp,V,Vp=profiles(phi)
    X=y*y/2
    # Solve the two uncombined Euler-Lagrange equations.
    R=(1-g)*X+5*X*X-V+3*(H*H+shear**2)
    B=gp*X-Vp-3*H*y*(1-g+10*X+3*gamma*H*y)
    dh,dy=np.linalg.solve([[2,-2*gamma*X],[6*gamma*X,1-g+30*X+6*gamma*H*y]],[-R,B])
    return y,dy,dh,H,shear

def surface(t,state):
    return profiles(state[0])[0]-1
surface.terminal=True
X0=max(np.roots([15,-.1,3*seed**2-1e-8]))
initial=[0,sqrt(2*X0),0,0,0]
def integrate(sign):
    result=solve_ivp(background,(0,sign*1e5),initial,events=surface,method='Radau',
                     rtol=3e-12,atol=1e-17,dense_output=True)
    assert result.status==1
    return result.sol,result.t[-1]
left,start=integrate(-1)
right,end=integrate(1)
_,_,Hin,Nin,Sin=left(start)
print('Proper endpoints',start,end,'fields',left(start)[0],right(end)[0],flush=True)
Z,T,U,W=np.eye(4)
J=np.block([[np.zeros((2,2)),np.eye(2)],[-np.eye(2),np.zeros((2,2))]])

def replay(angle,ratio,tol,*,return_flow=False):
    transverse=sin(radians(angle)) if angle else 0.
    axial=cos(radians(angle)) if angle!=90 else 0.
    def flow(t,frames=False):
        state=(left if t<0 else right)(t)
        phi,y,H,N,S=state
        shear=seed*exp(-3*N)
        g,_,V,_=profiles(phi)
        X=y*y/2
        b=gamma*y**3
        F=1+2e6*X**3
        G=1-1e7*X**3
        kx=transverse*exp(Nin-Sin-N+S)
        kz=axial*exp(Nin+2*Sin-N-2*S)
        length=hypot(kx,kz)
        k=ratio*abs(Hin)*length
        z=(kx/length)**2
        m=-3*shear*kx*kz/length**2
        d=1.5*z*shear
        p=H-shear+d
        ell=3*H-2*p
        A=matrix(ell,p,d,m,b,X,g,V,F,G,k)
        # Use local momenta in fixed units, with explicit volume dilution.
        scale=abs(Hin)
        B=-A[2:,:2]@np.array([Z,T])
        B[:2]+=scale*np.array([U,W])
        rates=np.linalg.solve(A[2:,2:],B)
        force=A[:2]@np.vstack((Z,T,rates))
        M=np.vstack((rates[:2],force/scale-3*H*np.array([U,W])))
        if frames=="augmented":
            return p-b/2,k,rates
        if not frames:
            return M
        _,dy,dh,_,_=background(t,state)
        D=p-b/2
        Dt=dh+3*H*(shear-d)+m*m-1.5*gamma*y*y*dy
        Gt=-3e7*X**2*y*dy
        C=X*(1-g+30*X)+3*H*b+.75*b*b
        P=np.array([[(ell*G+Gt)*D-G*Dt-F*D**2,-G*d],[-G*d,F]])
        out=[np.vstack((k*Z,k*T,rates[:2]))]
        for mu in [1e-6,1e-5,1e-4]:
            x=(D*k*Z+mu**2*G*scale*U/k)/(D*D+mu**2*G*G)
            a=(scale*(D*U+d*W)-G*k*k*Z)/sqrt(C)
            out.append(np.vstack((np.linalg.cholesky(P).T@np.array([x,k*T]),a,scale*W)))
        return out
    if return_flow:
        return flow
    ans=solve_ivp(lambda t,f:(flow(t)@f.reshape(4,4)).ravel(),(start,end),
                  np.eye(4).ravel(),method='LSODA',rtol=tol,atol=tol*1e-5)
    assert ans.success
    M=ans.y[:,-1].reshape(4,4)
    defect=np.linalg.norm(M.T@J@M*exp(3*(right(end)[3]-Nin))-J,np.inf)
    gains=[np.linalg.svd(np.linalg.solve(A.T,(B@M).T),compute_uv=False)[0]
           for A,B in zip(flow(start,True),flow(end,True),strict=True)]
    return np.array(gains),defect

if __name__=='__main__':
    rows=np.loadtxt(Path(__file__).with_name('finite-control.txt'),skiprows=2)
    assert len(rows)==21
    assert set(map(tuple,rows[:,:2]))=={(a,r) for a in (0,45,90)
        for r in (.01,.05,.5,5.,50.,500.,5000.)}
    table=Path(__file__).with_name('direction.tex').read_text().split(r'\begin{tabular}')[1].split(r'\end{tabular}')[0]
    paper={}
    for line in table.splitlines():
        if line and line[0].isdigit():
            r,*vals=map(float,line.split(chr(92))[0].replace(',','').split('&'))
            paper[r]=vals
    assert set(paper)=={.05,.5,5.,50.}
    errors=[]
    print('angle ratio metric mu6 mu5 mu4 reference_relative tolerance_relative volume_defect')
    for deg,ratio,*ref in rows:
        coarse,_=replay(deg,ratio,2e-10)
        values,err=replay(deg,ratio,2e-12)
        diffs=[max(abs(values/ref[:4]-1)),max(abs(values/coarse-1)),err]
        errors.append(diffs)
        print(int(deg),ratio,*('%.12g'%v for v in values),*('%.5g'%e for e in diffs),flush=True)
        if deg==90 and ratio in paper:
            for actual,target in zip(values[[0,1,3]],paper[ratio],strict=True):
                assert abs(actual-target)<(.5 if target>10000 else .005)
    worst=np.max(errors,axis=0)
    print('Maxima',*worst)
    assert np.all(worst<[1e-6,1e-5,1e-5])
    print('PASS: 12 manuscript values, 84 gain comparisons, 21 volume-adjusted form checks')
