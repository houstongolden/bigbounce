"""Replay the North software path using the frozen North wrapper and synthetic cells."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import reduce_north
import run_north as run

with run.module_path(run.ARCHIVE):
    import fresh

from allocation import CATALOG_NAMES


def reject(callback, fragment):
    try:
        callback()
    except ValueError as error:
        assert fragment in str(error), str(error)
    else:
        raise AssertionError(f"Expected rejection containing {fragment!r}")


def main():
    with tempfile.TemporaryDirectory(prefix="synthetic-", dir=HERE) as temp:
        workspace = Path(temp)
        output = workspace / "banks"
        output.mkdir()
        catalog = workspace / "immutable-catalog"
        catalog.mkdir()
        for name in CATALOG_NAMES:
            (catalog / name).write_text(name)
        manifest = workspace / "mock1-lrg-official.json"
        manifest.write_text("{}")
        before = {path.name: run.sha256(path) for path in catalog.iterdir()}
        prior = run.initial_lineage()
        assert len(prior) == 4800
        original_run = fresh.painter.run
        original_seed = fresh.SEEDS["NGC"]
        with redirect_stdout(io.StringIO()) as captured:
            run.run_banks(output, prior.copy(), fresh, run.BUNDLE, catalog, manifest,
                          seeds=run.SEEDS[:2], synthetic_fixture=True)
            assert fresh.painter.run is original_run and fresh.SEEDS["NGC"] == original_seed
            reject(lambda: reduce_north.reduce(output, synthetic_fixture=True), "Expected all 40")
            run.run_banks(output, prior.copy(), fresh, run.BUNDLE, catalog, manifest,
                          synthetic_fixture=True)
        events = [json.loads(line) for line in captured.getvalue().splitlines()]
        assert sum("starting_seed" in event for event in events) == 40
        assert [event["verified_existing_seed"] for event in events if "verified_existing_seed" in event] == list(run.SEEDS[:2])
        assert fresh.painter.run is original_run and fresh.SEEDS["NGC"] == original_seed
        assert before == {path.name: run.sha256(path) for path in catalog.iterdir()}

        reject(lambda: reduce_north.reduce(output), "Synthetic fixture mode")
        result = reduce_north.reduce(output, synthetic_fixture=True)
        assert result["status"] == "synthetic_fixture_verified"
        assert len(result["banks"]) == 40 and len(result["shells"]) == 9
        assert result["bootstrap"] == {"draws": 65_536, "seed": 2026121341, "generator": "PCG64"}
        assert result["banks"][-1]["lineage_count"] == 8000
        assert result["shell_9_covariance"]["ceiling"] == 1.05
        replay = reduce_north.reduce(output, synthetic_fixture=True)
        assert replay == result

        first = output / str(run.SEEDS[0]) / "raw.json"
        first.write_bytes(first.read_bytes() + b" ")
        reject(lambda: reduce_north.reduce(output, synthetic_fixture=True), "Invalid receipt seed or raw hash")
    print("PASS: actual South lineage anchors, North painter restoration, unchanged input names and bytes, "
          "partial-tranche gate, resumed writer, complete deterministic reducer, and raw tamper rejection")


if __name__ == "__main__":
    main()
