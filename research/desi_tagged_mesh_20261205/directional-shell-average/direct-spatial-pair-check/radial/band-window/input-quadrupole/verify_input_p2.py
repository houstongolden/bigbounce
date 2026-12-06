"""Independently recompute endpoint averages and the input-multipole sign test."""
import argparse
from hashlib import sha256
import json
from math import sqrt
from pathlib import Path
from statistics import covariance, mean, stdev

from scipy.stats import t


def ratio(a, b, sa, sb, tolerance):
    leading = b*b - (tolerance*sb)**2
    middle = 2*a*b
    constant = a*a - (tolerance*sa)**2
    discriminant = middle*middle-4*leading*constant
    if leading <= 0 or discriminant < 0:
        return None
    return [(-middle-sqrt(discriminant))/(2*leading),(-middle+sqrt(discriminant))/(2*leading)]


def verify(result, previous):
    payload = json.loads(result.read_text())
    source = previous.read_bytes()
    assert sha256(source).hexdigest() == payload['prior_monopole_result_sha256']
    earlier = json.loads(source)
    batches = payload['shared_endpoint_batches']
    n = len(batches)
    assert n == 32
    multiplier = float(t.ppf(1-.05/72,n-1))
    primary = float(t.ppf(1-.05/8,n-1))
    assert abs(multiplier-payload['symmetric_quadrupole_family_multiplier']) < 1e-12
    assert abs(primary-payload['primary_family_multiplier']) < 1e-12
    count = 0
    detailed, columns = [], []
    output_bin = payload['primary_output_index']
    for i,old_i in enumerate(payload['input_band_ids']):
        for c in range(3):
            for k in range(9):
                a = [batch[i][0][c][k] for batch in batches]
                b = [batch[i][1][c][k] for batch in batches]
                values = [(x+y)/2 for x,y in zip(a,b,strict=True)]
                columns.append(values)
                average,se = mean(values),stdev(values)/sqrt(n)
                assert abs(average-payload['symmetric_normalized_means'][i][c][k]) < 1e-13
                assert abs(se-payload['symmetric_mc_standard_errors'][i][c][k]) < 1e-13
                if c == 0:
                    continue
                lo,hi = average-multiplier*se,average+multiplier*se
                interval = payload['symmetric_quadrupole_joint_95_intervals'][i][c-1][k]
                assert max(abs(lo-interval[0]),abs(hi-interval[1])) < 1e-13
                count += lo>0 or hi<0
                if k != output_bin:
                    continue
                low,high = average-primary*se,average+primary*se
                endpoints = payload['primary_joint_95_intervals'][i][c-1]
                assert max(abs(low-endpoints[0]),abs(high-endpoints[1])) < 1e-13
                base = earlier['estimates'][old_i][c][k]
                base_se = earlier['standard_errors'][old_i][c][k]
                diagnostic = ratio(base,average,base_se,se,primary)
                detailed.append({'input_band':i,'output_order':c,'monopole_input':base,
                                 'quadrupole_input':average,'quadrupole_input_interval':[low,high],
                                 'cancellation_ratio':-base/average if diagnostic else None,
                                 'cancellation_ratio_interval':diagnostic,
                                 'input_endpoint_QSO':mean(a),'input_endpoint_LRG':mean(b),
                                 'input_endpoint_difference_se':stdev(x-y for x,y in zip(a,b,strict=True))/sqrt(n)})
    matrix = payload['symmetric_mean_covariance']
    error = max(abs(covariance(a,b)/n-actual)
                for a,row in zip(columns,matrix,strict=True) for b,actual in zip(columns,row,strict=True))
    assert error < 1e-13
    return {'primary':detailed,'resolved_symmetric_quadrupole_signs':count,
            'max_covariance_element_recompute_difference':error}



if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('result',type=Path)
    p.add_argument('older',type=Path)
    args = p.parse_args()
    print(json.dumps(verify(args.result,args.older),indent=2,allow_nan=False))
