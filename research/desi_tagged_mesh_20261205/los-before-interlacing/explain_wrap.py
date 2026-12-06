"""Isolate periodic wrap of the interlaced density before LOS weighting."""
import json
from pathlib import Path
import sys

import numpy as np
from pypower import CatalogMesh, MeshFFTPower

from confirm_sgc_low import EDGES

N = 96
BOX = 9000
SHIFT = (1, -1, 1)
AXES = (0, 1, 2)
ORIGINS = [np.zeros(3), np.array(SHIFT)*BOX/N]
DIRECTION = np.array([.42, -.61, -.6738])
DIRECTION /= np.linalg.norm(DIRECTION)


def fields(interlacing, points):
    result = []
    for center in ORIGINS:
        fields_by_order = []
        for point in points:
            coords = np.vstack((point, [13.,17.,19.]))
            mesh = CatalogMesh(coords, data_weights=np.array([1., 0.]),
                               boxsize=BOX, nmesh=N, boxcenter=center,
                               position_type='pos', resampler='tsc', interlacing=interlacing)
            fields_by_order.append(mesh.to_mesh(field='data', compensate=False))
        result.append(fields_by_order)
    return result


def evaluate(arrays, interlacing):
    transfer = dict(resampler='tsc', shotnoise=not bool(interlacing))
    powers = []
    for center, (left, right) in zip(ORIGINS, arrays, strict=True):
        poles = MeshFFTPower(left, right, boxcenter=center, ells=(0, 2),
                            edges=EDGES, los='firstpoint', wnorm=1., shotnoise_nonorm=0.,
                            compensations=[transfer,transfer]).poles
        powers.append(poles.get_power(remove_shotnoise=False, divide_wnorm=False).real)
    return powers[1]-powers[0]


def isolate(points):
    lost = np.zeros((N,)*3, dtype=bool)
    for axis, step in enumerate(SHIFT):
        strip = [slice(None)]*3
        strip[axis] = slice(step) if step>0 else slice(step,None)
        lost[tuple(strip)] = True
    loss_by_origin = [lost, np.roll(lost, tuple(-v for v in SHIFT), axis=AXES)]
    report = {}
    for interlacing in (0,2):
        arrays = fields(interlacing, points)
        difference = evaluate(arrays, interlacing)
        rolled = np.roll(arrays[0][0].value, tuple(-v for v in SHIFT), axis=AXES)
        aligned = np.max(abs(rolled-arrays[1][0].value))
        right_rolled = np.roll(arrays[0][1].value, tuple(-v for v in SHIFT), axis=AXES)
        right_aligned = np.max(abs(right_rolled-arrays[1][1].value))
        assert right_aligned < 1e-13
        assert aligned < 1e-13
        lost_mass = np.sum(abs(arrays[0][0].value[lost]))
        for boundary, (first, _) in zip(loss_by_origin, arrays, strict=True):
            first.value[boundary] = 0
        trimmed = evaluate(arrays, interlacing)
        assert np.max(abs(trimmed)) < 1e-10
        assert np.max(abs(difference[0])) < 1e-10
        report[str(interlacing)] = {
            'translated_first_field_linf': float(aligned),
            'translated_second_field_linf': float(right_aligned),
            'absolute_first_field_mass_on_wrapped_cells': float(lost_mass),
            'untrimmed_raw_quadrupole_linf': float(np.max(abs(difference[1]))),
            'raw_quadrupole_linf_with_first_field_wrap_strips_zeroed': float(np.max(abs(trimmed[1]))),
        }
    assert report['0']['untrimmed_raw_quadrupole_linf'] < 1e-10
    assert report['2']['untrimmed_raw_quadrupole_linf'] > 1e-8
    return report


def released_pair(catalogue):
    import hashlib
    from compare_resolution import FOLLOWUP_DRAWS, FOLLOWUP_SEED
    from confirm_sgc_low import NATIVE_SHA256, bind_inputs, bind_lrg, read_selection, sample_data

    receipt = (catalogue/'lrg-qso-native-results.json').read_bytes()
    assert hashlib.sha256(receipt).hexdigest() == NATIVE_SHA256
    identity = json.loads(receipt)['intake']['SGC']['low']
    _, qso = bind_inputs(catalogue)
    _, lrg = bind_lrg(catalogue, catalogue/'mock1-lrg-official.json')
    q = read_selection(qso['SGC']['random'])['low']
    l = read_selection(lrg['SGC']['random'])['low']
    rng = np.random.default_rng(np.random.SeedSequence(FOLLOWUP_SEED).spawn(1)[0])
    direction, r_a, r_b, *_ = sample_data(q, l, rng, identity, FOLLOWUP_DRAWS)
    return direction[0]*r_a[0], direction[0]*r_b[0]


if __name__ == '__main__':
    if len(sys.argv) == 2:
        report = isolate(released_pair(Path(sys.argv[1])))
        output = Path('released-pair-wrap-results.json')
    else:
        report = isolate([1373.21*DIRECTION, 2197.42*DIRECTION])
        output = Path('synthetic-wrap-results.json')
    output.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))
