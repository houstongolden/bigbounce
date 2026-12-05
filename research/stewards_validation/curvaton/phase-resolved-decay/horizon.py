"""Conditional plateau normalization and expansion horizon at the decay timescale."""
import json
import numpy as np
from resolve import HERE, A_S, D, INITIAL, propagate

s=json.loads((HERE/"results.json").read_text())
n=s["rows"][-1]["plateau_derivative"]
mt=n/(6*np.sqrt(A_S))
tensor=8/n**2
assert np.isclose(8/(36*mt**2)/A_S,tensor)
U=1000.
m_tb=(2*U/(3*(1+U**2)))/3
aosc=(1+U**2)**(1/3)*np.sqrt(3)
events=propagate(INITIAL,s["fixed_radiation"],2e-11,[20,50,100],decay_epoch=True)[:,0]
aH=aosc*np.exp(events[-1])*m_tb*D
assert abs(events[-2]-events[-1])<3e-6
print(json.dumps(dict(As=A_S,plateau_derivative=n,MtB=mt,conditional_EH_r=tensor,
    m_tB=m_tb,aosc_over_aB=aosc,H_equal_Gamma_N_after_osc_by_match=events.tolist(),
    aH_tB_over_aB=aH,protocol_edges_over_aH=(np.array([.0003,.03])/aH).tolist()),indent=2))
