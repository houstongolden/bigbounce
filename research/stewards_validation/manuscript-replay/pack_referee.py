"""Create a deterministic, offline review archive from named objects."""
from pathlib import Path
import hashlib,subprocess,sys,zipfile
from pinned_input import read,root

baseline='7198aeb0a22228c76333c3e62c6cb852f2b0ba1c'
clock='8a2f8f25c8fc4d68ac7bdcfdccf071020a7d0d60'
wave='190a13522684c3ae56db82bf087698e926ee631a'
fixed='a47440c28b36d6cd55ebd9dbc6025a19ba80098a'
proper='b2835515082150ff1b8546bbc555f2256f09948d'
review='6d7a840083b6d0d78c4e2b57a60f217c1af64614'
prefix='research/stewards_validation/'
packet=prefix+'manuscript-replay/'
ax=prefix+'axial-expansion-bracket/'
cu=prefix+'cubic-clock-persistence/'
files={}

def freeze(ref,path):
    files['frozen/'+ref+'/'+path]=read(ref,path)

for slug in ['axial-constraint-transfer','cubic-boundary-response']:
    freeze(baseline,'papers/'+slug+'/arxiv-submission.tar.gz')
freeze(clock,ax+'MANUSCRIPT.md')
freeze(fixed,ax+'mpfr-output.txt')
for name in ['fixed-clocks.txt','wave-scan.txt']:
    freeze(fixed,packet+name)
freeze(proper,packet+'proper-phase.txt')
freeze("a9686f86b111e3b710379a1c01aa9a5e96083beb",packet+"preparation.txt")
for name in ['matched-curvature.txt','matched-difference.txt','matched_curvature.py',
             'matched_difference.py','paper_check.py']:
    freeze(wave,cu+name)
for path in subprocess.check_output(['git','ls-tree','--full-tree','-r','--name-only',wave,
        'papers/cubic-boundary-response/code'],cwd=root,text=True).splitlines():
    if path.endswith('.py'):
        freeze(wave,path)
freeze(wave,'papers/cubic-boundary-response/data/transport-replay.json')
files['mpfr_check.cpp']=read(review,ax+'mpfr_check.cpp')
for name in ['axial-review.pdf','cubic-review.pdf','fixed_clocks.cpp','wave_scan.py',
             'proper_phase.py','wave-scan.txt','proper-phase.txt','fixed-clocks.txt',
             'axial.tex.in','cubic.tex.in','ROBUSTNESS.md']:
    files[name]=read(review,packet+name)
for name in ['candidates.py','check_candidates.py','pinned_input.py','referee.py','REFEREE.md']:
    files[name]=(root/name).read_bytes()
for name in ['preparation.py','preparation.txt','PRIOR-ART.md']:
    files[name]=read('a9686f86b111e3b710379a1c01aa9a5e96083beb',packet+name)
files['SHA256SUMS']=''.join(hashlib.sha256(data).hexdigest()+'  '+name+'\n'
                            for name,data in sorted(files.items())).encode()
with zipfile.ZipFile(sys.argv[1],'x') as out:
    for name,data in sorted(files.items()):
        out.writestr(zipfile.ZipInfo('bigbounce-review/'+name),data,compress_type=zipfile.ZIP_DEFLATED)
