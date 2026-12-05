"""Replay the released in-domain label disagreements without an inference run."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import numpy as np

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("probabilities", type=Path)
parser.add_argument("release_results", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()
path = args.probabilities
reference = json.loads(args.release_results.read_text())
source_hash = sha256(path.read_bytes()).hexdigest()
assert source_hash == "2d1f264ea595781b849ce0b0bcca7ab7ee9f23720c2cb8752ef24813ba7809ea"
with np.load(path, allow_pickle=False) as bundle:
    probabilities = bundle["probs"]
    angles = [int(angle) for angle in bundle["angles"]]
assert probabilities.shape == (40000, 2, 4, 3)
assert angles == [0, 90, 180, 270] and np.isfinite(probabilities).all()

# 0 = CW, 1 = CCW, 2 = not a spiral. Mirror swaps the two chirality labels.
original = {}
original_scores = {}
mirror_scores = {}
for index, angle in enumerate(angles):
    inverse = angles.index((-angle) % 360)
    view = probabilities[:, 0, index]
    reflected = probabilities[:, 1, inverse]
    original_scores[angle] = (view + reflected[:, [1, 0, 2]]) / 2
    mirror_scores[angle] = (probabilities[:, 1, index] + probabilities[:, 0, inverse][:, [1, 0, 2]]) / 2
    original[angle] = np.argmax(original_scores[angle], axis=1)
swap = np.array([1, 0, 2])
assert all(np.array_equal(mirror_scores[angle], original_scores[angle][:, swap]) for angle in (0, 180))

base = original[0]
rows = []
for angle in angles[1:]:
    rotated = original[angle]
    counts = np.bincount(3 * base + rotated, minlength=9).reshape(3, 3)
    retained = (base != 2) & (rotated != 2)
    disagreement = float((base[retained] != rotated[retained]).mean())
    measured = reference["results"]["all_drawn"]["per_theta"][str(angle)]
    assert int(retained.sum()) == measured["n_both_spiral"]
    assert abs(disagreement - measured["d_disagreement"]) < 1e-14

    # An invariant latent label can agree with the released orientation on every
    # retained galaxy. Fixed to that label across views, it still gives the
    # exact observed disagreement and respects mirrored handedness.
    truth = base[retained]
    e0 = float((base[retained] != truth).mean())
    e_rotated = float((rotated[retained] != truth).mean())
    assert e0 == 0 and e_rotated == disagreement
    rows.append({
        "angle": angle,
        "orientation_confusion_counts_cw_ccw_ns": counts.tolist(),
        "both_spiral": int(retained.sum()),
        "d": disagreement,
        "released_spiral_rotated_not": int(counts[:2, 2].sum()),
        "released_not_rotated_spiral": int(counts[2, :2].sum()),
        "counterexample_e0": e0,
        "counterexample_e_angle": e_rotated,
    })
# On the fixed all-four-view subset, choose whichever invariant label yields
# fewer mistakes per galaxy. This gives the sharp lower bound on the equal-
# orientation average error, while placing no lower bound on baseline error.
all_views = np.stack([original[angle] for angle in angles], axis=1)
all_spiral = (all_views != 2).all(axis=1)
labels = all_views[all_spiral]
cw_count = (labels == 0).sum(axis=1)
minimum_four_view_errors = int(np.minimum(cw_count, len(angles) - cw_count).sum())
baseline_truth = labels[:, :1]
actual_with_baseline_truth = int((labels != baseline_truth).sum())
assert actual_with_baseline_truth >= minimum_four_view_errors
output = {
    "probability_array_sha256": source_hash,
    "number_of_images": len(base),
    "reproduced_scope": "all_drawn, conditional on both classifier views yielding spiral labels",
    "mirror_equivariance_at_0_and_180": True,
    "rows": rows,
    "all_four_views_spiral": {
        "n": int(all_spiral.sum()),
        "minimum_errors": minimum_four_view_errors,
        "equal_orientation_mean_error_lower_bound": minimum_four_view_errors / labels.size,
        "equal_orientation_mean_error_when_released_view_is_perfect": actual_with_baseline_truth / labels.size,
    },
}
args.output.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")
for row in rows:
    print({key: value for key, value in row.items() if key != "orientation_confusion_counts_cw_ccw_ns"})
