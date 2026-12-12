"""Create a separate review candidate from the immutable cubic packet."""
import gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile
from pathlib import Path
if not __debug__:
    raise RuntimeError("Enable assertions")
dest=Path(sys.argv[1]).resolve()
dest.mkdir()
root=Path(__file__).resolve().parent
manifest=json.loads((root/'review-sources.json').read_text())
for kind in ('axial','cubic'):
    for key,ending in [('source','-source.tar.gz'),('pdf','.pdf')]:
        data=(root/(kind+'-review'+ending)).read_bytes()
        assert hashlib.sha256(data).hexdigest()==manifest[kind][key+'_sha256']
with tarfile.open(root/'cubic-review-source.tar.gz') as tar:
    files={m.name:tar.extractfile(m).read() for m in tar}
tex=files['main.tex'].decode()
def patch(old,new):
    global tex
    assert tex.count(old)==1
    tex=tex.replace(old,new)
patch('December 11, 2026','December 12, 2026')
patch('We make no observational prediction.',r'''On a modified exterior, the same interior signal can be erased in the truncated system by coordinated relative changes of about 16 parts per million in four early coefficients. The corresponding threshold at a later start is about 35 percent. We make no observational prediction.''')
patch(r'\section{Verification}',r'''\subsection{How precisely must the exterior data be prepared?}

We now change the contracting background. A
\href{https://github.com/houstongolden/bigbounce/blob/219f8ab74431bd48f064563f0faeb42e515a1984/research/stewards_validation/bianchi-dhost-axial/SMOOTH-EXTERIOR-BRIDGE.md}{smooth ADM transition}
connects a canonical exterior to the original interior.
It blends $H$ and the field velocity, matching volume
and shear, with the longitudinal scale anchored at the right
edge. The matter coefficients follow from the background
equations. The braiding and $X^3$ curvature correction
switch on over $-0.04-h<\phi<-0.04+h$, with
$h=0.005,0.010,0.015,0.020$. We keep the reference
shear seed, comoving $k$ and momentum units.

For each width, take the full reference state at the
right edge and propagate it backward through the
transition. Compare two starting fields on this new
trajectory. At either start the reconstructed data
recover the original exit coefficient
$\mathcal R_{\rm ref}\simeq0.00195289$. Keeping the
linear pair and zeroing the twelve higher coordinates
instead gives about $0.00724$ from $-0.16$ and
$7.74$--$7.75$ from $-5.1$.
The \href{https://github.com/houstongolden/bigbounce/blob/93ff8af5107308956099c61793187de425bc9f8d/research/stewards_validation/manuscript-replay/BRIDGE-FULL.md}{eight comparisons}
already show over $99.96\%$ of the signed exit gap
at the right edge. The large numbers are coefficients
of a formal expansion. No finite amplitude range is assumed.

Fix the linear pair. Only $x=(Z,P_Z,a_3,P_3)$ of the
higher data can affect this observable through cubic order.
The scalar pair is forced by the linear wave. In turn
the third harmonic is forced by that wave and the
scalar pair. Thus for a row $b$ and constant $c$,
$\mathcal R_3=c+bx$ exactly at retained order.
With $x$ evaluated on the reconstructed history,
\begin{align}
 \max_{|\delta x_i|\leq\eta|x_i|}
 \frac{|\delta\mathcal R_3|}{|\mathcal R_{\rm ref}|}
 &=\eta\,\mathcal G,\qquad
 \mathcal G=\frac{\sum_i|b_i x_i|}{|\mathcal R_{\rm ref}|}.
\end{align}
Choosing each error sign to align the four contributions
attains the bound. The smallest box permitting cancellation
has $\eta=1/\mathcal G$ for an exact match.

The \href{https://github.com/houstongolden/bigbounce/blob/ab668ada556b5359801b318f42b0c5b3d1ea394f/research/stewards_validation/manuscript-replay/BRIDGE-SENSITIVITY.md}{transported rows}
give $\mathcal G=61088$--$61099$ at $-5.1$ and
$2.817$--$2.818$ at $-0.16$. At the earlier start
the scalar terms alone contribute approximately $-61$
and $+55$ in the affine sum. Direct perturbations of
both signs test cancellation and doubling. The two
boxes constrain different coordinates along the same
history. They do not describe a common uncertainty
transported in time or a probability distribution.

\section{Verification}''')
patch('a matched exterior or cosmological state prescription','a uniquely selected exterior or cosmological state prescription')
patch('The three phase crossings illustrate',r'''In the modified exterior, reproducing the linear wave alone leaves the cubic prediction undetermined. The sensitivity of the reconstructed packet depends strongly on where the input errors are specified.

The three phase crossings illustrate''')
tex=tex.replace('[tbp]','[!t]').replace('table}[t]','table}[!t]').replace('figure*}[t]','figure*}[!t]').replace('table*}[t]','table*}[!t]')
i=tex.index(r'\begin{table*}')
j=tex.index(r'\end{table*}',i)+len(r'\end{table*}')
table=tex[i:j]
tex=tex[:i]+tex[j:]
anchor=r'\subsection{How precisely must the exterior data be prepared?}'
patch(anchor,table+'\n'+anchor)
i=tex.index(r'\begin{figure}')
j=tex.index(r'\section{Matching the incoming measurement}',i)
figures=tex[i:j]
tex=tex[:i]+tex[j:]
anchor=r'\section{Methods (numerics)}'
patch(anchor,figures+anchor)
files['main.tex']=tex.encode()
epoch=1797062400
archive=dest/'cubic-exterior-source.tar.gz'
with archive.open('xb') as raw,gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0) as stream:
    with tarfile.open(fileobj=stream,mode='w',format=tarfile.USTAR_FORMAT) as tar:
        for name,data in files.items():
            m=tarfile.TarInfo(name)
            m.size=len(data)
            m.mtime=epoch
            tar.addfile(m,io.BytesIO(data))
env=dict(os.environ,SOURCE_DATE_EPOCH=str(epoch),FORCE_SOURCE_DATE='1',TEXMFHOME=str(dest/'empty'))
for key in ('TEXINPUTS','BIBINPUTS','BSTINPUTS','TEXMFOUTPUT'):
    env.pop(key,None)
for name in ('source','replay'):
    work=dest/name
    with tarfile.open(archive) as tar:
        tar.extractall(work,filter='data')
    for n in range(3):
        with (work/f'pass{n}.txt').open('wb') as log:
            subprocess.run(['pdflatex','-no-shell-escape','-halt-on-error','-interaction=nonstopmode','main.tex'],
                           cwd=work,env=env,stdout=log,check=True)
    log=(work/'main.log').read_text()
    assert not re.search(r'Overfull|undefined|multiply defined|^!|Token not allowed',log,re.M)
    assert all((work/k).read_bytes()==v for k,v in files.items())
    subprocess.run(['bibtex','main'],cwd=work,env=env,stdout=subprocess.DEVNULL,check=True)
    assert (work/'main.bbl').read_bytes()==files['main.bbl']
pdf=dest/'cubic-exterior.pdf'
shutil.copyfile(work/'main.pdf',pdf)
assert pdf.read_bytes()==(dest/'source/main.pdf').read_bytes()
for f in (pdf,archive):
    print(hashlib.sha256(f.read_bytes()).hexdigest(),f.name,sep='  ')
