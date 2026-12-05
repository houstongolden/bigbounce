"""Two deterministic Eq. 8 waves; independent ADM and four-dimensional curvature paths."""
import json
from itertools import product
import numpy as np

P=np.array([1,1,0]); Q=np.array([0,1,2]); K=P+Q
KH=K/np.linalg.norm(K)
E=np.cross(KH,[0,0,1]); E/=np.linalg.norm(E)
T=-1.; CS=1.


def fields(n,t,eps,vector):
    pos=np.indices((n,n,n))*2*np.pi/n
    phase=lambda k:np.einsum("i,ijkl->jkl",k,pos)
    H=2/t; a=t*t
    z=np.zeros((n,)*3); zd=z.copy(); S=np.zeros((3,n,n,n))
    for k,amp,angle in [(P,1.,0.),(Q,.7,.4)]:
        w=CS*np.linalg.norm(k)
        def mode(u):return np.exp(-1j*w*u)*(1-1j/(w*u))/u**2
        m=eps*amp*np.exp(1j*(phase(k)+angle))*mode(t)/mode(T)
        md=m*(-1j*w-2/t+1j/(w*t*t)/(1-1j/(w*t)))
        beta=-m/H-1.5*md/(CS**2*(k@k))
        z+=m.real; zd+=md.real
        for i in range(3): S[i]+=(1j*k[i]*beta).real
    # Eq. 31: minus G in the covariant shift. Align its phase to allow interference.
    if np.ndim(vector)==0:
        S-=vector*eps**2*E[:,None,None,None]*np.cos(phase(K)+.4)
    else:
        S-=2*eps**2*np.real(vector[:,None,None,None]*np.exp(1j*phase(K)))
    return a*np.exp(z),a*np.exp(zd/H),a*a*S,H+zd


def derivative(x,i):
    n=x.shape[-1]; axis=x.ndim-3+i
    shape=[1]*x.ndim;shape[axis]=n
    wave=np.fft.fftfreq(n)*n
    wave[n//2]=0
    return np.fft.ifft(np.fft.fft(x,axis=axis)*(1j*wave.reshape(shape)),axis=axis).real


def extrinsic(n,t,eps,vector):
    u,lapse,S,logdot=fields(n,t,eps,vector)
    d=[derivative(np.log(u),i) for i in range(3)]
    def conn(m,i,j):
        return (m==i)*d[j]+(m==j)*d[i]-(i==j)*d[m]
    extr=np.empty((3,3,n,n,n))
    for i,j in product(range(3),repeat=2):
        extr[i,j]=((derivative(S[i],j)+derivative(S[j],i))/2-sum(conn(m,i,j)*S[m] for m in range(3))
                   -(i==j)*u*u*logdot)/lapse
    return u,conn,extr


def adm(n,t,eps,vector):
    u,conn,extr=extrinsic(n,t,eps,vector)
    curl=np.empty_like(extr)
    for i,h in product(range(3),repeat=2):
        j,k=(i+1)%3,(i+2)%3
        curl[i,h]=(derivative(extr[k,h],j)-derivative(extr[j,h],k)-
                   sum(conn(m,j,h)*extr[k,m]-conn(m,k,h)*extr[j,m] for m in range(3)))/u**3
    return (curl+curl.swapaxes(0,1))/2


def metric(n,t,eps,vector):
    u,L,S,_=fields(n,t,eps,vector)
    g=np.zeros((4,4,n,n,n)); g[0,0]=-L*L+np.sum(S*S,axis=0)/u**2
    g[0,1:]=g[1:,0]=S
    for i in range(3): g[i+1,i+1]=u*u
    return g


def spacetime(n,t,eps,vector):
    h=.0002
    g=metric(n,t,eps,vector)
    dt=sum(w*metric(n,t+h*j,eps,vector) for j,w in [(-2,1),(-1,-8),(1,8),(2,-1)])/(12*h)
    dg=np.array([dt,*[derivative(g,i) for i in range(3)]])
    inv=np.moveaxis(np.linalg.inv(np.moveaxis(g,(0,1),(-2,-1))),(-2,-1),(0,1))
    normal=-inv[:,0]/np.sqrt(-inv[0,0])
    u=np.sqrt(g[1,1])
    G=np.empty((4,4,4,n,n,n))
    for m,b,c in product(range(4),repeat=3):
        G[m,b,c]=sum(inv[m,h]*(dg[b,h,c]+dg[c,h,b]-dg[h,b,c]) for h in range(4))/2
    # R_(i n j l) in the orthonormal tetrad; cyclic pairs (j,l).
    mix=np.zeros((3,3,n,n,n))
    for h in range(3):
        j=(h+1)%3+1;l=(h+2)%3+1
        for m,b in product(range(4),repeat=2):
            riem=(derivative(G[m,l,b],j-1)-derivative(G[m,j,b],l-1)
                  +sum(G[m,j,c]*G[c,l,b]-G[m,l,c]*G[c,j,b] for c in range(4)))
            mix[:,h]+=g[1:,m]*normal[b]*riem/u**3
    ric=np.array([mix[(i+2)%3,(i+1)%3]-mix[(i+1)%3,(i+2)%3] for i in range(3)])
    B=-mix.copy()
    for i,h in product(range(3),repeat=2):
        j,l=(h+1)%3,(h+2)%3
        B[i,h]+=((i==j)*ric[l]-(i==l)*ric[j])/2
    return B


def coeff(B):
    return (np.fft.fftn(B,axes=(2,3,4))/B.shape[-1]**3)[(slice(None),slice(None),*K)]


def pair(z):
    return [float(z.real),float(z.imag)]


def run():
    rows=[]; sequence=[]
    for n,eps in [(12,.01),(16,.01),(16,.005),(24,.005),(24,.0025)]:
        tensors=[]; errors=[]
        for vec in (0,1):
            B=adm(n,T,eps,vec);full=spacetime(n,T,eps,vec)
            b=coeff(B)/eps**2; direct=coeff(full)/eps**2
            assert np.max(abs(b-direct))<1e-6
            assert np.max(abs(direct-direct.T))<1e-6
            tensors.append(b)
            errors.append(float(np.max(abs(b-direct))))
        scalar,total=tensors
        if n==24: sequence.append(tensors)
        proj=lambda b:(np.eye(3)-np.outer(KH,KH))@b@KH
        v,vsum=proj(scalar),proj(total); shift=vsum-v
        shift_exact=np.cross(KH,E)*(K@K)*np.exp(.4j)/8 # positive Fourier coefficient, minus G shift
        assert np.max(abs(shift-shift_exact))<3*eps**2
        rows.append(dict(n=n,epsilon=eps,scalar_tensor=[[pair(x) for x in row] for row in scalar],
                         scalar_v=[pair(x) for x in v],sum_v=[pair(x) for x in vsum],
                         scalar_vector_power=float(np.vdot(v,v).real),shift_vector_power=float(np.vdot(shift,shift).real),
                         cross_vector_power=float(2*np.vdot(v,shift).real),total_vector_power=float(np.vdot(vsum,vsum).real),
                         scalar_tensor_norm=float(np.vdot(scalar,scalar).real),total_tensor_norm=float(np.vdot(total,total).real),
                         spacetime_errors_scalar_and_total=errors))
    scalar,total=(4*np.array(sequence[1])-np.array(sequence[0]))/3
    v,combined=proj(scalar),proj(total)
    delta=combined-v
    exact=9*np.cross(KH,E)*np.exp(.4j)/8
    np.testing.assert_allclose(delta,exact,rtol=1e-8,atol=2e-9)
    return dict(rows=rows,leading=dict(scalar_v=[pair(x) for x in v],
        scalar=float(np.vdot(v,v).real),shift=float(np.vdot(delta,delta).real),
        cross=float(2*np.vdot(v,delta).real),total=float(np.vdot(combined,combined).real),
        scalar_tensor_norm=float(np.vdot(scalar,scalar).real),
        total_tensor_norm=float(np.vdot(total,total).real)))


if __name__=="__main__":print(json.dumps(run(),indent=2))
