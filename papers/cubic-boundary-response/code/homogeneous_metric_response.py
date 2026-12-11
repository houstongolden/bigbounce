"""Linear retarded homogeneous response to a standing tensor wave at order A²."""


from axial_dhost import BETA


def scalar_terms(point, beta=BETA):
    p,l,b,x,g,V,F,G,C = point
    r = (-2*(p+l)+2*b/3,-2*p+b/3)
    W = (p-b/2,l-b/2)
    pressure = (1-g)*x+beta*x*x-V
    # This is h0 - r · h0,r at the background point, equivalently -L0/V.
    m = p*p+2*p*l-b*(2*p+l)/3-pressure
    return r,W,m


def force(point,H,state,T,Q, *, beta=BETA):
    w,e,a,d = state
    *_,F,G,C = point
    r,W,m = scalar_terms(point, beta)
    j1,j2 = 2*a-r[0]*w,a+d-r[1]*w
    source = T+G*Q
    alpha = (W[0]*j1+W[1]*j2+source)/(2*C)
    l1,l2 = -j2/2+W[0]*alpha,(j2-j1)/2+W[1]*alpha
    return (2*l1+l2,l2,-3*H*a-m*w+r[0]*l1+r[1]*l2+T-F*Q,
            -3*H*d+2*F*Q), alpha
