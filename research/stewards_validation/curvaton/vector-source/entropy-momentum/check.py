"""Two stationary-background spectator waves, measured by the uniform-primary-field normal."""
import json
import numpy as np

P=np.array([1,1,0]); Q=np.array([0,1,2])
M=1.; EPS=.01; A=1.; TAU=-1.


def frequency(k,t):
    w=np.linalg.norm(k)
    return np.exp(-1j*w*t)*(1-1j/(w*t))/t**2


def rate(k,t):
    w=np.linalg.norm(k)
    return -1j*w-2/t+(1j/(w*t*t))/(1-1j/(w*t))


def run(n,q):
    p=P;k=p+q;kh=k/np.linalg.norm(k);pt=np.eye(3)-np.outer(kh,kh)
    r=np.indices((n,n,n))*2*np.pi/n
    phi=lambda v:np.einsum("i,ijkl->jkl",v,r)
    sp,sq=np.sqrt(3)*M*EPS/2*np.array([1.,.7*np.exp(.4j)])
    dp,dq=sp*rate(p,TAU),sq*rate(q,TAU)
    exact=-1j*np.cross(p,q)*(dp*sq-dq*sp)/(2*M**2*A**2*np.linalg.norm(k))
    # Real scalar field, derivatives in time by centered fourth-order stencil.
    def wave(t):
        return 2*np.real(sp*np.exp(1j*phi(p))*frequency(p,t)/frequency(p,TAU)
                        +sq*np.exp(1j*phi(q))*frequency(q,t)/frequency(q,TAU))
    dt=1e-4
    dot=sum(c*wave(TAU+i*dt) for i,c in [(-2,1),(-1,-8),(1,8),(2,-1)])/(12*dt)
    grid=np.meshgrid(*([np.fft.fftfreq(n)*n]*3),indexing="ij",sparse=True)
    def deriv(x,i):
        return np.fft.ifftn(1j*grid[i]*np.fft.fftn(x)).real
    j=-dot*np.array([deriv(wave(TAU),i) for i in range(3)])/A
    def coef(x):
        return np.fft.fftn(x,axes=(-3,-2,-1))[(...,*k)]/n**3
    Gk=2*A*(pt@coef(j))/(M**2*(k@k))
    G=2*np.real(Gk[:,None,None,None]*np.exp(1j*phi(k)))
    # Covariant shift = -a²G. Compute K, then symmetrized curl in the orthonormal frame.
    K=np.array([[-A*(deriv(G[i],l)+deriv(G[l],i))/2 for l in range(3)] for i in range(3)])
    curl=np.array([[deriv(K[(i+2)%3,l],(i+1)%3)-deriv(K[(i+1)%3,l],(i+2)%3)
                    for l in range(3)] for i in range(3)])
    B=(curl+curl.swapaxes(0,1))/(2*A**3)
    V=pt@coef(B)@kh
    fluxcurl=np.array([deriv(j[(i+2)%3],(i+1)%3)-deriv(j[(i+1)%3],(i+2)%3) for i in range(3)])/A**2
    flux_V=coef(fluxcurl)/(2j*np.linalg.norm(k)/A*M**2)
    np.testing.assert_allclose(V,exact,atol=1e-15,rtol=1e-8)
    np.testing.assert_allclose(V,flux_V,atol=1e-15)
    return dict(n=n,p=p.tolist(),q=q.tolist(),analytical_power=float(np.vdot(exact,exact).real),
                adm_power=float(np.vdot(V,V).real),power_over_eps4=float(np.vdot(V,V).real/EPS**4),
                vector=[[float(z.real),float(z.imag)] for z in V],
                max_complex_error=float(np.max(np.abs(V-exact))),flux_error=float(np.max(np.abs(V-flux_V))))


if __name__=="__main__":
    print(json.dumps([run(n,q) for n in [12,24] for q in [Q,np.array([0,1,1])]],indent=2))
