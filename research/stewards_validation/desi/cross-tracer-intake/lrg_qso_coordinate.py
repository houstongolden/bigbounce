"""Calculate exactly co-located QSO–LRG pairs without using identity keys."""
import argparse
import json
from pathlib import Path

import numpy as np

from paired_fits_intake import ROLES, SIDES, Selection, bind_lrg, read_selection
from qso_overlap import bind_inputs

COORDINATE_KEY = np.dtype([("ra","f8"),("dec","f8"),("z","f8")])


def groups(sample):
    keys = np.ascontiguousarray(sample.coordinates, dtype=np.float64).view(COORDINATE_KEY).reshape(-1)
    unique, slots, count = np.unique(keys, return_inverse=True, return_counts=True)
    weight = np.bincount(slots, weights=sample.weights)
    return unique, count, weight


def positional_overlap(first, second, first_groups, second_groups):
    ak, an, aw = first_groups
    bk, bn, bw = second_groups
    _, left, right = np.intersect1d(ak,bk,assume_unique=True,return_indices=True)
    count = int(an[left] @ bn[right])
    weight = float(aw[left] @ bw[right])
    id_count = 0
    id_weight = 0.
    if count:
        _, oi, oj = np.intersect1d(first.ids,second.ids,assume_unique=True,return_indices=True)
        same = np.equal(first.coordinates[oi],second.coordinates[oj]).all(axis=1)
        id_count = int(same.sum())
        id_weight = float(first.weights[oi[same]] @ second.weights[oj[same]])
    return dict(position_groups=len(left),coincident_pairs=count,
                coincident_pairs_equal_ids=id_count,coincident_pairs_unequal_ids=count-id_count,
                weight_product=weight,weight_product_equal_ids=id_weight,
                weight_product_unequal_ids=weight-id_weight)


def fixture():
    positions = np.array([[1.,2.,.9],[1.,2.,.9],[3.,4.,1.]])
    first = Selection(np.array([1,2,3]),positions,np.array([1.,2.,4.]))
    second = Selection(np.array([1,6]),positions[[0,2]],np.array([2.,3.]))
    test = positional_overlap(first,second,groups(first),groups(second))
    assert test==dict(position_groups=2,coincident_pairs=3,coincident_pairs_equal_ids=1,
                      coincident_pairs_unequal_ids=2,weight_product=18.,
                      weight_product_equal_ids=2.,weight_product_unequal_ids=16.)
    return test


def analyze(first, second):
    grouped_first = {role:groups(sample) for role,sample in first.items()}
    grouped_second = {role:groups(sample) for role,sample in second.items()}
    alpha_a, alpha_b = (catalog["tracer"].weights.sum()/catalog["random"].weights.sum()
                       for catalog in (first,second))
    signs = ({"tracer":1.,"random":-alpha_a},{"tracer":1.,"random":-alpha_b})
    terms = {}
    white = 0.
    for role_a in ROLES:
        for role_b in ROLES:
            values = positional_overlap(first[role_a],second[role_b],
                                        grouped_first[role_a],grouped_second[role_b])
            scaled = float(values["weight_product"]*signs[0][role_a]*signs[1][role_b])
            terms[f"{role_a}_{role_b}"] = dict(**values,signed_fkp_numerator=scaled)
            white += scaled
    return dict(terms=terms, exact_coordinate_white_numerator=white)


def run(root, manifest):
    checked_fixture = fixture()
    qso_proof, qso_paths = bind_inputs(root)
    lrg_proof, lrg_paths = bind_lrg(root, manifest)
    output = {}
    for cap in qso_paths:
        qso = {role:read_selection(qso_paths[cap][role]) for role in ROLES}
        lrg = {role:read_selection(lrg_paths[cap][role]) for role in ROLES}
        for side in SIDES:
            output[f"{cap}_{side}"] = analyze({role:qso[role][side] for role in ROLES},
                                           {role:lrg[role][side] for role in ROLES})
    return dict(realization="mock1",key="exact binary64 RA DEC Z",fixture=checked_fixture,
                qso_inputs=qso_proof["caps"],lrg_inputs=lrg_proof,regions=output)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog_dir",type=Path)
    parser.add_argument("manifest",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    args.output.write_text(json.dumps(run(args.catalog_dir.resolve(),args.manifest),
                                      indent=2,allow_nan=False)+"\n")
