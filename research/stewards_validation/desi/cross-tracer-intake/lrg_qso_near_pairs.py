"""Bound finite-resolution effects for near-coincident DESI LRG–QSO pairs."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from lrg_qso_native import fft_catalog
from paired_fits_intake import ROLES, SIDES, bind_lrg, read_selection
from qso_overlap import bind_inputs

RADII = (.001, .01, .1)
KMAX = .02


def nearby(first, second):
    pairs = first.sparse_distance_matrix(second, RADII[-1], output_type="coo_matrix")
    return pairs.row, pairs.col, pairs.data


def fixture():
    a = np.array([[0.,0.,0.],[0.,0.,0.],[1.,1.,1.]])
    b = np.array([[0.,0.,0.],[.08,0.,0.],[1.01,1.,1.]])
    distance = np.linalg.norm(a[:,None]-b[None,:],axis=-1)
    row, col, actual = nearby(cKDTree(a),cKDTree(b))
    assert len(row)==(distance<=RADII[-1]).sum()
    assert len(set(zip(row,col)))==len(row)
    np.testing.assert_allclose(actual,distance[row,col],rtol=1e-12)
    return len(row)


def region(first, second, reference):
    catalogs = [fft_catalog(sample) for sample in (first,second)]
    lookups = []
    for data,dw,random,rw in catalogs:
        alpha=dw.sum()/rw.sum()
        lookups.append({"tracer":(cKDTree(data),dw),"random":(cKDTree(random),-alpha*rw)})
    spectra = np.array([reference["spectra"][order]["raw_real"] for order in ("qso_lrg","lrg_qso")])
    peak = np.max(np.abs(spectra),axis=(0,2))
    terms = {r: {} for r in RADII}
    for role_a in ROLES:
        for role_b in ROLES:
            tree_a,wa=lookups[0][role_a]
            tree_b,wb=lookups[1][role_b]
            i,j,distance = nearby(tree_a,tree_b)
            products = wa[i]*wb[j]
            for r in RADII:
                select = distance<=r
                terms[r][f"{role_a}_{role_b}"] = dict(
                    pairs=int(select.sum()),signed_numerator=float(products[select].sum()),
                    absolute_weight_sum=float(np.abs(products[select]).sum()))
    result = []
    for r,groups in terms.items():
        total = sum(v["absolute_weight_sum"] for v in groups.values())
        bounds = (KMAX*r)**2*total/2*np.array([1,5])
        result.append(dict(radius=r, terms=groups,
                           pair_count=sum(v["pairs"] for v in groups.values()),
                           signed_numerator=sum(v["signed_numerator"] for v in groups.values()),
                           absolute_weight_sum=total,
                           absolute_weight_over_peak_p0=total/peak[0],
                           deviation_bound_over_native_peak=(bounds/peak).tolist()))
    return dict(results=result,peak_raw_cross=peak.tolist())


def run(root, manifest_path, reference):
    check = fixture()
    _, qso_path = bind_inputs(root)
    _, lrg_path = bind_lrg(root, manifest_path)
    output = {}
    for cap in qso_path:
        qso = {role:read_selection(qso_path[cap][role]) for role in ROLES}
        lrg = {role:read_selection(lrg_path[cap][role]) for role in ROLES}
        for side in SIDES:
            key = f"{cap}_{side}_96"
            output[key] = region({role:qso[role][side] for role in ROLES},
                                 {role:lrg[role][side] for role in ROLES},
                                 reference["regions"][key])
    return dict(realization="mock1", upper_k=KMAX, fixture_pairs=check, regions=output)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog_dir",type=Path)
    parser.add_argument("manifest",type=Path)
    parser.add_argument("native_receipt",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    result=run(args.catalog_dir.resolve(),args.manifest,json.loads(args.native_receipt.read_text()))
    args.output.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
