"""Build a deterministic review-source archive. Run beside direction.tex."""
import gzip
import hashlib
from pathlib import Path
import tarfile

with open('direction-source.tar.gz','wb') as target:
    with gzip.GzipFile(filename='',mode='wb',fileobj=target,mtime=0) as stream:
        with tarfile.open(mode='w',fileobj=stream,format=tarfile.USTAR_FORMAT) as tar:
            for name in ('direction.tex','angle-envelope.png','coefficient-region.png','augmented-gain.png'):
                info = tarfile.TarInfo(name)
                info.size = Path(name).stat().st_size
                info.mode = 0o644
                with open(name,'rb') as f:
                    tar.addfile(info,f)
for name in ('direction-source.tar.gz','direction.pdf'):
    print(hashlib.sha256(Path(name).read_bytes()).hexdigest(),name,sep='  ')
