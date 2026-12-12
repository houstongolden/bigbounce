"""Read a pinned input from a portable snapshot or the original Git checkout."""
from pathlib import Path
import subprocess

root=Path(__file__).resolve().parent

def read(ref,path):
    if (root/'frozen').is_dir():
        return (root/'frozen'/ref/path).read_bytes()
    return subprocess.check_output(['git','show',ref+':'+path],cwd=root)
