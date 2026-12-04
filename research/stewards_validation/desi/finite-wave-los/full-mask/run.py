"""Stream the authorized catalog and persist the verified compact response."""
import json
import time

from stream import HERE, read_mask
from transform import analyze, oracle


def main():
    started = time.monotonic()
    direct_checks = oracle()
    mask, provenance = read_mask()
    meshes = analyze(mask)
    receipt = {
        "protocol": "a750c8dfc032fe0a2ad80b0c340559f50b8e4900",
        "provenance": provenance,
        "direct_checks": direct_checks,
        "meshes": meshes,
        "elapsed_seconds": time.monotonic() - started,
    }
    temporary = HERE / "results.partial"
    temporary.write_text(json.dumps(receipt, indent=2, allow_nan=False) + "\n")
    temporary.replace(HERE / "results.json")


if __name__ == "__main__":
    main()
