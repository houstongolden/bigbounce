"""Replay all primary development fits on the matched profile experiment."""
import json

import numpy as np

from check import HERE, regional_path, rms


def run():
    z = np.load(HERE.parent/'profile-recovery/fits.npz',allow_pickle=False)
    np.testing.assert_array_equal(z['seeds'],np.arange(472000,472064))
    train = np.load(HERE.parents[1]/'powers.npz',allow_pickle=False)['coeff'][:64]
    spectra = z['powers'][:,:,:,:,0].reshape(64,2,3,2,18)
    archived = z['estimates'][:,:,:,:,0]
    results = {}
    for ci, target in enumerate(z['targets']):
        for gi, geom in enumerate(['native','support']):
            paths = [regional_path(train[:,r,0].reshape(64,3,18),spectra[:,ci,2,r],spectra[:,ci,gi,r])
                     for r in range(2)]
            start,end,pred = [np.column_stack([p[i] for p in paths]) for i in range(3)]
            for matrix,index in [(start,2),(end,gi)]:
                np.testing.assert_allclose(matrix,archived[:,ci,index],atol=1e-9,rtol=0)
            ties = [dict(seed=int(z['seeds'][tie['phase_index']]),region=['low','high'][r],
                         path_fraction=tie['path_fraction'],jump_in_f=tie['jump_in_f'])
                    for r,p in enumerate(paths) for tie in p[3]]
            results[f'{ci}_{geom}'] = dict(regional_targets=target.tolist(),endpoint_hits=int((abs(end)>=200-1e-8).sum()),
                regional_paths=128,interior_ties=ties,realized_contrast_change_rms=rms(np.diff(end-start,axis=1)),
                tangent_prediction_error_rms=rms(np.diff(pred-end,axis=1)),
                clipped_tangent_prediction_error_rms=rms(np.diff(np.clip(pred,-200,200)-end,axis=1)))
    return results


if __name__=='__main__':
    data=run()
    (HERE/'matched-results.json').write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')
    for k,r in data.items(): print(k,r['regional_targets'],r['endpoint_hits'],len(r['interior_ties']),
                                  max((t['jump_in_f'] for t in r['interior_ties']),default=0),r['tangent_prediction_error_rms'])
