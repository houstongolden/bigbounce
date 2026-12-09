"""Freeze the assigned bank receipts into a private completion index."""

import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import stat
from tempfile import TemporaryDirectory

from intake import SCHEMA, digest, encode, require
from verify_banks import check_completion, check_worklist, read_json, read_private


def assemble(worklist, receipt, key, archive, painter, historical_pin):
    require(digest(painter) and digest(historical_pin), "Invalid painter or historical ledger pin")
    commitment, _, jobs, _ = check_worklist(worklist, receipt, key)
    require(archive.is_dir() and not archive.is_symlink(), "Expected a private archive directory")

    banks = []
    descriptor = os.open(archive / ".writer.lock", os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    with os.fdopen(descriptor, "rb") as lock:
        require(stat.S_ISREG(os.fstat(lock.fileno()).st_mode), "Expected a regular writer lock")
        fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
        for job in jobs:
            folder = archive / str(job["seed"])
            require(folder.is_dir() and not folder.is_symlink(), "Expected an assigned bank directory")
            raw = folder / "raw.json"
            require(raw.is_file() and not raw.is_symlink(), "Expected a completed raw bank")
            result = read_json(read_private(folder / "completion.json"))
            require(type(result["seed"]) is int and type(result["realization"]) is int
                    and result["realization"] == job["realization"],
                    "Completion identity mismatch")
            check_completion(job, result, painter, historical_pin)
            banks.append(result)

    return {"schema": SCHEMA, "commitment": commitment, "banks": banks}


def publish_private(path, document):
    payload = encode(document) + b"\n"
    with TemporaryDirectory(dir=path.parent) as staging:
        staged = Path(staging) / "index"
        descriptor = os.open(staged, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, "wb") as output:
            output.write(payload)
        os.link(staged, path)
    return hashlib.sha256(payload).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("worklist", "receipt", "custody-key", "archive", "private-out"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    for name in ("painter-bundle-sha256", "historical-sha256"):
        parser.add_argument(f"--{name}", required=True)
    args = parser.parse_args()
    try:
        index = assemble(
            read_json(read_private(args.worklist)), read_json(read_private(args.receipt)),
            read_private(args.custody_key), args.archive, args.painter_bundle_sha256,
            args.historical_sha256,
        )
        pin = publish_private(args.private_out, index)
        print(json.dumps({"banks": len(index["banks"]), "index_sha256": pin}, sort_keys=True))
    except (ValueError, KeyError, TypeError, OSError, ArithmeticError):
        parser.exit(2, "Completion index rejected: check the private inputs and writer state\n")


if __name__ == "__main__":
    main()
