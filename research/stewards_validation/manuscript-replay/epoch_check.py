"""Proper-time background and frozen 14-state checks of branch selection."""
from clock_epoch import turn,partner,end,sol,score,trajectory
from clock_phase import d,early,cut,axis,rhs,basis,intervals,params
from tensor_state_transport import feedback_equations,ATOL
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

# Reintegrate background in proper time directly from the shared bounce data.
def proper(time,state):
    phi,h,y,s=state
    return [y,*rhs(phi,h,y,s)]
evolution=solve_ivp(proper,(0.,1.),[0.,*sol(0.)[:3]],method='Radau',
                     rtol=2e-13,atol=[1e-15,1e-18,1e-16,1e-19],dense_output=True)
assert evolution.success
bg=evolution.sol
t_exit=brentq(lambda t:bg(t)[0]-end,.85,.93)
t_turn=brentq(lambda t:proper(t,bg(t))[1],.81,.87)
t_partner=brentq(lambda t:bg(t)[1]-bg(t_exit)[1],.75,t_turn)
print('proper-time partner, turn, exit',t_partner,t_turn,t_exit)
for q,t in [(partner,t_partner),(turn,t_turn),(end,t_exit)]:
    print('proper minus field, phi H',bg(t)[0]-q,bg(t)[1]-sol(q)[0])
    assert abs(bg(t)[0]-q)<1e-10 and abs(bg(t)[1]-sol(q)[0])<1e-14

full,local=feedback_equations(sol,axis,d['fixed_hubble_unit'],d['fixed_momentum_unit'],d['fixed_k'])
def evolve(left,right,w):
    res=solve_ivp(full,(left,right),w,method='DOP853',atol=ATOL,rtol=2e-12,dense_output=True)
    assert res.success
    return res.sol
def wave(t):
    *_,F,G,K,D,B,C,m=params(early)
    scale=K*np.sqrt(F)/m
    a,b=.8192279148168076,-.46656965309535636
    w=np.zeros(14)
    w[:2]=[a*np.cos(t)-b*np.sin(t)/scale,b*np.cos(t)+a*np.sin(t)*scale]
    w[:2]=evolve(early,cut,w)(cut)[:2]
    return evolve(cut,.16,w)
def clocks(q,w):
    h,y,s,*_=sol(q)
    p,l=h-s,h+2*s
    dh=rhs(q,h,y,s)[0]
    _,_,_,_,_,A,v,_,(Z,alpha,xi),_,zd,_=local(q,w)
    delay=(xi+3*h*alpha-2*zd)/(3*dh)
    return [9*w[12]+2*A*Z,9*(w[12]+delay*(v/2-l*A/4))+2*A*(Z+p*delay)]
angles=.29+np.pi*np.arange(4)/4
waves=[wave(t) for t in angles]
read=trajectory('DOP853',0.)
for q in [partner,end,.12,.16]:
    a,b=np.linalg.solve(basis(angles),[clocks(q,w(q)) for w in waves]).T
    f=sum(hi-lo for lo,hi in intervals(a,b))/np.pi
    print('full system phi, fraction',q,f)
    np.testing.assert_allclose([a[0],b[0],f],score(read,q),rtol=2e-8,atol=1e-12)
z=wave(0.)
late=brentq(lambda q:clocks(q,z(q))[1],.14,.16)
assert abs(late-.1597559907)<1e-9
print('late full root',late)
