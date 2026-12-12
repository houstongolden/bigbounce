"""Fourth-order harmonic dynamics, with a chosen incoming momentum convention."""
import numpy as np
from clock_replay import initial,augmented,d,local,flow,sol,solve_ivp
from axial_dhost import matter
from fourth_sources import project


def stage(phi,x,*,background=sol,fields=local):
    H,y,s,*_ = background(phi)
    vol,_,K,F,G,A,v,(w,E,a0),(Z,a2,xi),hom,zd,_ = fields(phi,x[:14])
    g,_,V,_ = matter(phi)
    P,L,X,b,q = H-s,H+2*s,y*y/2,.003*y**3,K*K
    wd,ed = hom[:2]
    unit = d['fixed_momentum_unit']/vol
    args = (P,L,X,g,V,b,q,w,E,a0,a2,xi,Z,zd,wd,ed,v,(x[9]+x[11])*unit,
            x[13]*unit,A,x[8]+x[10],x[12])
    D,B,delta = P-b/2,P+L-b,L-P
    C = X*(1-g+30*X)+3*H*b+3*b*b/4
    return args,(D,B,C,delta,F,G,q,unit,y)


def response(state,sources,params):
    D,B,C,delta,F,G,q,unit,y = params
    rates = []
    for i,n in enumerate((2,4)):
        z,p = state[2*i:2*i+2]
        rn,rs,rm,rz = sources[i]
        u = unit*p
        k2 = n*n*q
        beta = (D*u-((B-D)*delta+G*k2)*z+(B-D)*rs-D*rm-rn)/C
        dz = delta*z+D*beta-rs
        shift = u+dz-B*beta-rm
        dp = (k2*(F*z+G*beta)-delta*shift+rz)/unit
        rates.extend([dz,dp,beta])
    return np.array(rates)[[0,1,3,4,2,5]]


def evolve(phi,x):
    args,params = stage(phi,x)
    out = response(x[17:21],project(args),params)
    return np.r_[augmented(phi,x[:17]),out/params[-1]]
