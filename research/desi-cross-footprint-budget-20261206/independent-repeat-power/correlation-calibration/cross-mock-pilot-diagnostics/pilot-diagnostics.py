"""Summarize blinded shell 9 contrasts from the frozen 320-bank pilot layout."""

import argparse
import json
import re
from pathlib import Path

import numpy as np

MOCK_COUNT = 8
BATCH_COUNT = 2
BANKS_PER_CAP = 10
CAPS = ("north", "south")


def read_batch(batch, digests):
    values = []
    for cap in CAPS:
        group = batch[cap]
        hashes = group["bank_sha256"]
        if len(hashes) != BANKS_PER_CAP or len(set(hashes)) != BANKS_PER_CAP:
            raise ValueError("Expected ten distinct archive digests per cap and batch")
        if any(not re.fullmatch("[0-9a-f]{64}", digest) for digest in hashes):
            raise ValueError("Expected lowercase SHA-256 bank digests")
        if digests.intersection(hashes):
            raise ValueError("A bank digest was reused")
        digests.update(hashes)
        ratio = group["log_sd_ratio"]
        if type(ratio) not in (float, int) or not np.isfinite(ratio):
            raise ValueError("The log SD ratio must be a finite number")
        values.append(ratio)
    return values[0] - values[1]


def cross_batch_covariance(contrasts):
    centered = contrasts - contrasts.mean(axis=-2, keepdims=True)
    return (centered[..., 0] * centered[..., 1]).sum(axis=-1) / (contrasts.shape[-2] - 1)


def summarize(payload):
    if payload["shell"] != 9:
        raise ValueError("Expected the frozen shell 9 endpoint")
    mocks = payload["mocks"]
    if len(mocks) != MOCK_COUNT:
        raise ValueError("Expected exactly eight blinded mock labels")
    labels = [row["label"] for row in mocks]
    if labels != [f"blind-{index:02d}" for index in range(1, MOCK_COUNT + 1)]:
        raise ValueError("Expected the frozen blind-01 through blind-08 label sequence")
    digests = set()
    contrasts = []
    for row in mocks:
        if len(row["batches"]) != BATCH_COUNT:
            raise ValueError("Expected two independently allocated batches per mock")
        contrasts.append([read_batch(batch, digests) for batch in row["batches"]])
    contrasts = np.asarray(contrasts)
    differences = contrasts[:, 0] - contrasts[:, 1]
    noise = differences**2 / 2
    leave_one_out = [float(cross_batch_covariance(np.delete(contrasts, index, axis=0))) for index in range(MOCK_COUNT)]
    return {
        "scope": "Blinded pilot diagnostics only, no significance or transfer decision",
        "shell": 9,
        "verified_distinct_digest_count": len(digests),
        "mean_log_sd_ratio_contrast": float(contrasts.mean()),
        "cross_batch_covariance": float(cross_batch_covariance(contrasts)),
        "leave_one_mock_out_covariance_range": [min(leave_one_out), max(leave_one_out)],
        "average_within_mock_variance_proxy": float(noise.mean()),
        "batches": [
            {"label": label, "cap_contrasts": pair.tolist(), "squared_batch_difference_over_two": float(proxy)}
            for label, pair, proxy in zip(labels, contrasts, noise, strict=True)
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    print(json.dumps(summarize(json.loads(args.manifest.read_text())), indent=2))


if __name__ == "__main__":
    main()
