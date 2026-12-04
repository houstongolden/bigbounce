"""Recover native weighted noise and compare homogeneous Poisson support densities."""
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DESI = HERE.parents[2]
WAVE = HERE.parents[1]


def calculate():
    native = json.loads((DESI/'fit-dev/fft-full.json').read_text())
    inputs = json.loads((HERE.parent/'input.json').read_text())['inputs']
    results = {}
    for i, (region, folder) in enumerate([('low','angular-response'),('high','radial-latitude')]):
        cell = native['splits']['NGC_'+region]
        selection = WAVE/folder/'selected.f64'
        with selection.open('rb') as handle:
            assert hashlib.file_digest(handle,'sha256').hexdigest() == inputs[i]['sha256']
        w = np.memmap(selection, mode='r',dtype='<f8').reshape(-1,4)[:,3]
        assert len(w)==cell['n_random'] and np.isclose(w.sum(),cell['sum_random'],rtol=1e-12)
        data_sum, norm, power = cell['sum_data'], cell['wnorm'], cell['shotnoise']
        random_squared = np.einsum('i,i->',w,w)
        random_term = cell['alpha']**2*random_squared
        data_squared = power*norm-random_term
        effective_data = data_sum**2/data_squared
        sub = w[7::16]
        effective_support = sub.sum()**2/np.einsum('i,i->',sub,sub)
        assert 0 < effective_data <= cell['n_data'] and len(sub)==inputs[i]['selected']
        d = effective_data/effective_support
        results[region] = dict(raw_objects=cell['n_data'],raw_support=len(sub),raw_ratio=cell['n_data']/len(sub),
            data_sum=data_sum,data_squared_sum_inferred=data_squared,random_sum=w.sum(),
            random_squared_sum=random_squared,subset_random_sum=sub.sum(),effective_data=effective_data,
            effective_support=effective_support,effective_random=w.sum()**2/random_squared,
            alpha=cell['alpha'],wnorm=norm,shot_total=power,shot_data=data_squared/norm,
            shot_random=random_term/norm,reciprocal_data_shot=norm/data_squared,
            effective_volume=data_sum**2/norm,d_scalar=d,full_draw_noise_relative_to_native_data={str(v):d/v for v in (1.,.1)},
            half_draw_noise_relative_to_native_data={str(v):2*d/v for v in (1.,.1)})
    return results


if __name__=='__main__':
    (HERE/'occupancy.json').write_text(json.dumps(calculate(),indent=2)+'\n')
