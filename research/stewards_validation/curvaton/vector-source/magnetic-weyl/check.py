"""Magnetic Weyl of an isolated linear shift in an FLRW metric."""
import json
import numpy as np


def test(n,k,a,scalar=False):
    k=np.array(k); kn=np.linalg.norm(k); kh=k/kn
    pol=np.cross(k,[0,0,1]); pol=pol/np.linalg.norm(pol)
    amp=.02
    phase=np.einsum("i,ijkl->jkl",k,np.indices((n,n,n))*2*np.pi/n)
    wave=np.cos(phase)
    shift=(kh if scalar else pol)[:,None,None,None]*wave*amp
    def fd(f,j):
        return (-np.roll(f,-2,j)+8*np.roll(f,-1,j)-8*np.roll(f,1,j)+np.roll(f,2,j))/(12*2*np.pi/n)
    grad=np.array([[fd(shift[i],j) for j in range(3)] for i in range(3)])
    extrinsic=(grad+grad.swapaxes(0,1))*a/2
    curl=np.empty_like(extrinsic)
    for i in range(3):
        j,l=(i+1)%3,(i+2)%3
        for t in range(3):
            curl[i,t]=(fd(extrinsic[l,t],j)-fd(extrinsic[j,t],l))/a**3
    adm=(curl+curl.swapaxes(0,1))/2
    # Independent conformally flat calculation: linear R_i0jl and R_0l
    # from spectral second derivatives, subtract Ricci traces before Hodge dual.
    grid=np.meshgrid(*([np.fft.fftfreq(n)*n]*3),indexing="ij",sparse=True)
    modes=np.fft.fftn(shift,axes=(1,2,3))
    def second(i,j,l):
        return np.fft.ifftn(-grid[j]*grid[l]*modes[i]).real
    ricci=np.array([sum(second(j,i,j)-second(i,j,j) for j in range(3))/2 for i in range(3)])
    dual=np.empty_like(curl)
    for i in range(3):
        for t in range(3):
            j,l=(t+1)%3,(t+2)%3
            riemann=(second(j,i,l)-second(l,i,j))/2
            dual[i,t]=-(riemann-((i==j)*ricci[l]-(i==l)*ricci[j])/2)/a**2
    transverse=np.cross(kh,pol)
    coefficient=-(np.outer(kh,transverse)+np.outer(transverse,kh))*amp*kn**2/(4*a**2)
    if scalar: coefficient*=0
    theory=coefficient[:,:,None,None,None]*wave
    def stats(B):
        v=np.einsum("ij...,j->i...",B,kh)
        v-=kh[:,None,None,None]*np.einsum("i,i...->...",kh,v)
        return dict(mean_B2=float(np.mean(np.sum(B*B,axis=(0,1)))),
                    projected_cosine_amplitude=float(2*np.mean(np.einsum("i,i...->...",transverse,v)*wave)),
                    max_tensor_error=float(np.max(abs(B-theory))))
    assert np.max(abs(dual-theory))<2e-11
    return dict(n=n,k=k.tolist(),a=a,scalar=scalar,theory=stats(theory),adm_fd4=stats(adm),dual_riemann=stats(dual))


if __name__=="__main__":
    rows=[test(n,[1,2,2],2,scalar) for scalar in (False,True) for n in (16,32,64)]
    rows.extend([test(32,[2,4,4],2),test(32,[1,2,2],4)])
    for start in (0,3):
        errors=[rows[start+i]["adm_fd4"]["max_tensor_error"] for i in range(3)]
        assert errors[0]/errors[1]>12 and errors[1]/errors[2]>14
    print(json.dumps(rows,indent=2))
