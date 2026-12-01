#!/usr/bin/env python3
"""Rebuild namaster-proof-0.1.8.tar.gz deterministically from the committed tree.

Run from the repository root AFTER the version-bump patch has been applied and
committed:  python3 project-context/release_kits/P1B/make_software_archive.py OUT.tar.gz
The sha256 of OUT.tar.gz must equal the value recorded in ARTIFACTS.md.
"""
import gzip, io, os, subprocess, sys, tarfile
out = sys.argv[1]
P = "packages/namaster-proof/"
files = sorted(subprocess.check_output(["git", "ls-files", P], text=True).split())
buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode="w") as t:
    for f in files:
        ti = tarfile.TarInfo("namaster-proof-0.1.8/" + f[len(P):])
        ti.size = os.path.getsize(f); ti.mtime = 0; ti.mode = 0o644; ti.uid = ti.gid = 0; ti.uname = ti.gname = ""
        with open(f, "rb") as fh: t.addfile(ti, fh)
with open(out, "wb") as o:
    with gzip.GzipFile(fileobj=o, mode="wb", mtime=0, filename="") as g: g.write(buf.getvalue())
print("wrote", out)
