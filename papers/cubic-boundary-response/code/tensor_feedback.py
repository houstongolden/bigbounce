"""Retarded tensor response at order epsilon^3 from both forced metric sectors."""


import math

import numpy as np

from axial_cubic import local_terms
from axial_dhost import BETA, COEFFICIENTS
from homogeneous_metric_response import force
from homogeneous_tensor_contact import coefficients
from second_harmonic_response import auxiliary_sources, regular_scalar


def tensor_sources(A,v,K,F,G,homogeneous,second):
    """Return (amplitude rate, momentum rate per background volume) for each leg."""
    w,e,lapse0 = homogeneous
    Z,lapse2,shift2 = second
    gradient0=F*(w-2*e)+G*lapse0
    gradient2=2*F*Z+G*lapse2
    kinetic2=lapse2-2*Z
    return ((v*(lapse0-w),-gradient0*K*K*A),
            (v*kinetic2/2-shift2*A/4,gradient2*K*K*A/2+shift2*v/4),
            (v*kinetic2/2+shift2*A/4,-3*gradient2*K*K*A/2+3*shift2*v/4))


def feedback_equations(sol, axis, H0, momentum_unit, k):
    """Use one canonical normalization at every integration or restart slice."""
    def material(phi):
        h,y,_,_,mean=sol(phi)
        return h,y,math.exp(3*mean),local_terms(sol,axis,phi,COEFFICIENTS["x3"]),coefficients(sol,phi),BETA

    return feedback_equations_for_material(material, H0, momentum_unit, k)


def feedback_equations_for_material(material, H0, momentum_unit, k):
    """Use the same ADM vertices with locally evaluated material coefficients."""
    def local(phi,state):
        H,y,volume,terms,homogeneous_point,beta=material(phi)
        D,C,B,delta,F,G,ai2,_=terms
        K=k*math.sqrt(ai2)
        A,P,w,e,pw,pe,Z,Pz=state[:8]
        v=P*momentum_unit/volume
        T,Q=v*v/2,(K*A)**2/2
        q=4*K*K
        flow0,alpha0=force(homogeneous_point,H,(w,e,H0*pw,H0*pe),T,Q,beta=beta)
        flow2,dpz,alpha2,xi2,_=regular_scalar(
            Z,Pz*momentum_unit/volume,(D,C,B,delta,F,G,q),auxiliary_sources(A,v,K,F,G))
        return volume,y,K,F,G,A,v,(w,e,alpha0),(Z,alpha2,xi2),flow0,flow2,dpz

    def rhs(phi,state):
        volume,y,K,F,G,A,v,h0,h2,flow0,flow2,dpz=local(phi,state)
        dw,de,da,dd=flow0
        equations=[v,-volume*F*K*K*A/momentum_unit,dw,de,da/H0,dd/H0,flow2,dpz*volume/momentum_unit]
        for mode,(a,p),(da,dp) in zip((1,1,3),np.reshape(state[8:],(3,2)),
                                      tensor_sources(A,v,K,F,G,h0,h2),strict=True):
            equations.extend((p*momentum_unit/volume+da,volume/momentum_unit*(-mode**2*F*K*K*a+dp)))
        return np.array(equations)/y

    return rhs, local
