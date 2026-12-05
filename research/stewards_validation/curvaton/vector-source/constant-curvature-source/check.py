"""Two real scalar waves on a periodic cube [0,2pi)^3. NumPy alone."""
import json
import numpy as np


def test(n,p,q):
    p,q=np.asarray(p),np.asarray(q)
    k=p+q
    kk=k@k
    e=p-k*(p@k)/kk
    e=e/np.linalg.norm(e)
    pos=np.indices((n,n,n))*2*np.pi/n
    phase=lambda v: np.einsum("i,ijkl->jkl",v,pos)
    scalar=np.cos(phase(p))+np.cos(phase(q))
    z=np.fft.fftn(scalar)
    grid=np.meshgrid(*([np.fft.fftfreq(n)*n]*3),indexing="ij",sparse=True)
    l2=sum(g*g for g in grid)
    E=np.divide(1.5*z,l2,out=np.zeros_like(z),where=l2>0)
    def real(m):
        return np.fft.ifftn(m).real
    g=[real(1j*j*z) for j in grid]
    h=[[real(-i*j*E) for j in grid] for i in grid]
    hL=[[real(i*j*l2*E) for j in grid] for i in grid]
    S=np.zeros((3,3),complex)
    for b in range(3):
        for a in range(3):
            product=5.25*g[b]*g[a]-sum(hL[i][b]*h[i][a]+h[i][b]*hL[i][a] for i in range(3))
            S[b,a]=np.fft.fftn(product)[tuple(k)]/n**3
    raw=1j*(e@S@k)/kk
    def kernel(u,v):
        den=1/(u@u)+1/(v@v)
        physical=(e@u)*(k@v)*(-5.25+2.25*(u@v)*den)
        printed=(e@u)*(k@u)*(5.25+2.25*(kk+u@u)*den)
        return np.array([physical,printed])/(4*kk) # both cosine Fourier amplitudes = 1/2
    ordered=kernel(p,q); swapped=kernel(q,p)
    physical,printed=ordered+swapped
    delta=4.5*(e@p)*(p@p-q@q)*(1/(p@p)+1/(q@q))/4
    np.testing.assert_allclose(raw,1j*physical,atol=2e-13)
    np.testing.assert_allclose(printed-physical,delta,atol=2e-13)
    return dict(n=n,p=p.tolist(),q=q.tolist(),polarization=e.tolist(),real=float(raw.real),
                imag=float(raw.imag),ordered_imag=ordered.tolist(),swapped_imag=swapped.tolist(),
                eq114_imag=physical,eq118_imag=printed,printed_minus_realspace_imag=delta)


if __name__=="__main__":
    print(json.dumps([test(n,[1,2,0],q) for n in (16,32) for q in ([2,0,1],[2,1,1])],indent=2))
