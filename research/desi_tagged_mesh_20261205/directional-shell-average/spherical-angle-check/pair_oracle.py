"""Compare a sparse exact j0 sum to the same finite angular quadratures."""
import json
import numpy as np

from angular_average import RULES, RADIUS, analytic_checks, rule
from dense_wave import BOX, DenseOperator
from shell_average import peak_relative, phase_sum
from test_weighted_interlace import FourierStencil


def main():
    left = np.array([[150.,220.,280.],[-2400.,1700.,1150.]])
    right = np.array([[220.,320.,440.],[2150.,-2100.,860.]])
    weights = np.array([[1.0,.72],[.55,1.25]])
    k = 2*np.pi*RADIUS/BOX
    delta = (left[:,None,:]-right[None,:,:]).reshape(-1,3)
    kr = k*np.linalg.norm(delta,axis=1)
    stencil = FourierStencil(96)
    direct = np.array([stencil.powers(a,b)*weights[0,i]*weights[1,j]
                       for i,a in enumerate(left) for j,b in enumerate(right)])
    expectation = np.einsum('p,pcb->cb',np.sinc(kr/np.pi),direct)
    uniform_peak = np.max(np.sum(abs(direct),axis=0),axis=1)
    comparisons = []
    for order, rotation in RULES:
        directions, coefficients = rule(order,rotation)
        fixed = coefficients @ np.cos(k*(directions@delta.T))
        approximation = np.einsum('p,pcb->cb',fixed,direct)
        error = np.max(abs(expectation-approximation),axis=1)
        comparisons.append({'order':order,'rotated':rotation,'pair_j0':fixed.tolist(),
                            'pairwise_max_absolute_j0_error':float(np.max(abs(fixed-np.sinc(kr/np.pi)))),
                            'max_curve_error_relative_to_abs_pair_peak':(error/uniform_peak).tolist(),
                            'max_curve_error_relative_to_exact_peak':peak_relative(expectation,approximation).tolist(),
                            'generic_analytic_check':analytic_checks(directions,coefficients)})
    painter = DenseOperator(96)
    unit = np.array([1.,2.,3.])/np.sqrt(14)
    painted = phase_sum(painter,[left,right],weights,1.,RADIUS*unit)
    reverse = phase_sum(painter,[left,right],weights,1.,-RADIUS*unit)
    sparse = np.einsum('p,pcb->cb',np.cos(k*delta@unit),direct)
    repaint_error = peak_relative(sparse,painted)
    antipodal_error = peak_relative(painted,reverse)
    assert max(repaint_error) < 1e-10 and max(antipodal_error) < 1e-12
    print(json.dumps({'scope':'four synthetic weighted pairs on the same estimator grid',
                      'kr':kr.tolist(),'analytic_pair_j0':np.sinc(kr/np.pi).tolist(),
                      'curve_channels':['P0','P2 QSO first','P2 LRG first'],
                      'max_sparse_vs_dense_repaint_error':repaint_error.tolist(),
                      'max_antipodal_error':antipodal_error.tolist(),
                      'comparisons':comparisons},indent=2,allow_nan=False))


if __name__=='__main__':
    main()
