"""Re-evaluate the reference slope on the archived exit state."""
import subprocess, sys, tempfile
from pathlib import Path
import tarfile, io
ref='190a13522684c3ae56db82bf087698e926ee631a'
paths=['papers/cubic-boundary-response/code','papers/cubic-boundary-response/data',
       'research/stewards_validation/cubic-clock-persistence']
with tempfile.TemporaryDirectory(dir=sys.argv[1]) as tmp:
    raw=subprocess.check_output(['git','archive',ref,*paths],cwd=Path(__file__).resolve().parents[3])
    with tarfile.open(fileobj=io.BytesIO(raw)) as archive:
        archive.extractall(tmp,filter='data')
    subprocess.run([sys.executable,'-B','-c',"""
from matched_curvature import signal, d, end
for method in ('DOP853','Radau'):
    slope=signal(end,d['methods'][method]['direct_exit_state'])[1]
    print(method,slope,-3.5264481684e-8/slope)
""",'refined'],cwd=Path(tmp)/paths[2],check=True)
