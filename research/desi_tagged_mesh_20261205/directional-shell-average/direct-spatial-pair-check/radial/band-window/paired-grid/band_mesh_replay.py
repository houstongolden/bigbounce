"""Diagnose a selected coarse-grid cross-seed discrepancy."""
import argparse
import json
from pathlib import Path

import numpy as np

from band_mesh import BAND_IDS, bind_anchor, draw
from band_profile import BANDS, PILOT_SIZE, draw as full_draw, fit, lookup_values
from direct_pairs import GROUPS, FourierStencil, PairLookup
from radial_baseline import setup
from radial_profile import read_references

SEED = 20261205680
BIN = 3
BATCH_SIZE = 8192


def evaluate(catalogue, angular, directory, destination):
    anchor_result = bind_anchor(directory/'band-profile.json')
    anchor,native,positions,weights,peaks = setup(catalogue,angular)
    reference,hashes = read_references(anchor,peaks,directory)
    assert hashes==anchor_result['control_hashes']
    norm = weights[0].sum()*weights[1].sum()/native['normalization']/peaks
    probability = [w/w.sum() for w in weights]
    stencil = FourierStencil(96)
    np.testing.assert_array_equal(stencil.counts*2,native['mode_counts'])
    lookup = PairLookup(BIN,stencil)
    seen = []
    for seed in (20261205678,20261205679):
        token = np.random.SeedSequence(seed).spawn(1)[0]
        a,b,exact,control = draw(token,positions,probability,1024)
        a2,b2,e2,c2 = full_draw(token,positions,weights,1024)
        for x,y in ((a,a2),(b,b2),(exact,e2[:,BAND_IDS]),(control,c2)):
            np.testing.assert_array_equal(x,y)
        values = lookup_values(lookup,a,b)
        full_beta = fit(values,e2,c2)[BAND_IDS]
        sub_beta = fit(values,exact,control)
        np.testing.assert_allclose(sub_beta,full_beta,atol=1e-13,rtol=1e-12)
        seen.append(float(np.max(abs(sub_beta-full_beta))))
    split = np.random.SeedSequence(SEED).spawn(GROUPS+1)
    a,b,exact,control = draw(split[0],positions,probability,PILOT_SIZE)
    beta = fit(lookup_values(lookup,a,b),exact,control)
    batches = []
    for index,seed in enumerate(split[1:],start=1):
        a,b,exact,control = draw(seed,positions,probability,BATCH_SIZE)
        values = lookup_values(lookup,a,b)
        target = (exact.T@values)/len(a)*norm
        centered = (control.T@values)/len(a)*norm-reference[:,:,BIN]
        batches.append(target-np.einsum('bcj,jc->bc',beta,centered))
        if index%8==0:
            print(f'Independent coarse replay {index}/{GROUPS}',flush=True)
    values = np.array(batches)
    mean = values.mean(axis=0)
    se = values.std(axis=0,ddof=1)/np.sqrt(GROUPS)
    record = {'scope':'selected coarse-grid diagnostic for cross-seed discrepancy',
              'seed':SEED,'pilot_pairs':PILOT_SIZE,'validation_pairs':GROUPS*BATCH_SIZE,
              'output_bin_index':BIN,'output_k':anchor_result['output_k'][BIN],
              'band_indices':BAND_IDS,'bands':BANDS[BAND_IDS].tolist(),
              'same_seed_max_control_coefficient_difference':max(seen),
              'mean':mean.tolist(),'standard_error':se.tolist(),'batches':values.tolist()}
    with destination.open('x') as stream:
        json.dump(record,stream,indent=2,allow_nan=False)
        stream.write('\n')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('catalogue',type=Path)
    cli.add_argument('angular',type=Path)
    cli.add_argument('directory',type=Path)
    cli.add_argument('output',type=Path)
    args = cli.parse_args()
    evaluate(args.catalogue,args.angular,args.directory,args.output)
