"""Kinetic and elapsed graphs in background proper time, then normalized phase."""
from types import SimpleNamespace
import numpy as np

if not __debug__:
    raise RuntimeError("Assertions required")

n = 128
x = np.arange(n)*2*np.pi/n
freq = np.fft.fftfreq(n,1/n)
c1,c2,c3,c4 = [np.cos(i*x) for i in range(1,5)]


def dx(f):
    return np.fft.ifft(1j*freq*np.fft.fft(f)).real


def primitive(f):
    z = np.fft.fft(f)
    z[0] = 0
    v = np.fft.ifft(z/(1j*np.where(freq==0,1,freq))).real
    return v-v[0]


def kinetic(p):
    T = p.alpha/p.r
    return T,(p.beta+T*p.adot-p.ydd*T*T/2)/p.r


def elapsed(p):
    return p.h,p.j-p.alpha*p.h


def phase(p,T,D):
    J2 = p.eta+p.L*T
    J4 = (p.etad*T+p.L*D+p.Ld*T*T/2+J2**2/2+
          p.shift*dx(T)-p.q*dx(T)**2/2)
    f = primitive(J2)
    g = primitive(J4-J2.mean()*J2)
    return -f,f*dx(f)-g


def contrast(p,T,D):
    # Differences relative to the field slice. Pure order-4 scalar and
    # order-5 tensor terms at fixed time cancel from this comparison.
    b,c = phase(p,T,D)
    t1 = p.A*c1
    t3 = p.a+p.v*c1*T
    t5 = p.da*T+c1*(p.v*D+p.acc*T*T/2)
    z2 = p.z+p.H*T
    z4 = p.zd*T+p.H*D+p.Hd*T*T/2
    delta3 = p.v*c1*T+b*dx(t1)
    r5 = t5+b*dx(t3)+c*dx(t1)+b*b*dx(dx(t1))/2
    w4 = z4+b*dx(z2)
    # Integrate the second tensor derivative twice by parts.
    cubic = 9*delta3-2*dx(p.H*T)*dx(t1)
    fifth = 9*r5-2*(dx(w4)*dx(t1)+dx(z2)*dx(delta3)+dx(p.H*T)*dx(p.a))
    return np.array([2*np.mean(c3*r) for r in (cubic,fifth)])


def direct(p,T,D,s):
    # Finite graph of synthetic time polynomials, no inverse phase expansion.
    dt = s*T+s*s*D
    t = (p.A+p.v*dt+p.acc*dt**2/2)*c1+s*(p.a+dt*p.da)+s*s*.27*c3
    z = p.H*dt+p.Hd*dt**2/2+s*(p.z+dt*p.zd)+s*s*.16*c4
    N = 1+s*(p.alpha+p.adot*dt)+s*s*p.beta
    l = p.L*dt+p.Ld*dt**2/2+s*(p.eta+p.etad*dt)
    J = np.sqrt(np.exp(2*l)*(1+s*p.shift*dx(dt))**2-p.q*(N*dx(dt))**2)
    J /= J.mean()
    w = x+primitive(J)
    return 2*np.mean(dx(t)*(-3*np.sin(3*w)-2*dx(z)*np.cos(3*w)/J))


def test():
    rng = np.random.default_rng(7198)
    worst = 0
    for _ in range(12):
        def draw():
            return rng.uniform(-.6,.6)
        def even():
            return draw()+draw()*c2
        p = SimpleNamespace(A=draw(),v=draw(),acc=draw(),eta=draw(),etad=draw(),
                            L=draw(),Ld=draw(),H=draw(),Hd=draw(),z=even(),zd=even(),
                            a=draw()*c1+draw()*c3,da=draw()*c1+draw()*c3,
                            alpha=even(),adot=even(),beta=even()+draw()*c4,
                            r=1+draw(),ydd=draw(),q=.5,shift=draw()*np.sin(2*x),
                            h=even(),j=even()+draw()*c4)
        for graph in (kinetic,elapsed):
            T,D = graph(p)
            expected = contrast(p,T,D)
            # Fourth-order graph variations must enter linearly even on
            # top of a nonuniform second-order tilt. Include null modes.
            L2 = 4.5*p.v+(2*p.H-2.25*p.L)*p.A
            L4 = 4.5*p.v+(-4*p.H+1.125*p.L)*p.A
            for mode,weight in ((0,0),(2,L2),(4,L4),(6,0)):
                delta = contrast(p,T,D+np.cos(mode*x))-expected
                assert np.allclose(delta,[0,weight],rtol=0,atol=1e-11)
            zero = np.zeros(n)
            def diff(s):
                return direct(p,T,D,s)-direct(p,zero,zero,s)
            def estimate(s):
                pos,neg = diff(s),diff(-s)
                return np.array([(pos-neg)/(2*s),(pos+neg)/(2*s*s)])
            result = (4*estimate(.001)-estimate(.002))/3
            worst = max(worst,max(abs(result-expected)))
            assert np.allclose(result,expected,rtol=0,atol=2e-8)
    print('24 graph projections, worst absolute difference',worst)


if __name__ == '__main__':
    test()
