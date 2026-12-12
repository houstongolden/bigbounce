"""Create a separate review candidate from the immutable axial packet."""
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
with tarfile.open(root/'axial-review-source.tar.gz') as tar:
    files={m.name:tar.extractfile(m).read() for m in tar}
tex=files['main.tex'].decode()
def patch(old,new):
    global tex
    assert tex.count(old)==1
    tex=tex.replace(old,new)
patch('December 11, 2026','December 12, 2026')
patch('Sixteen sampled finite-wavenumber transfers remain regular.',
      r'''Sixteen sampled finite-wavenumber transfers remain regular.
At the crossing, curvature and its proper-time rate miss a momentum datum. Pairing curvature with the perturbation of normal expansion on the same field slice recovers that datum. Using curvature and half the canonical momentum per background volume as input coordinates, we bound the absolute determinant of the map to curvature and expansion between 0.99 and 1.01 on the isotropic trajectory and a calibrated shear interval.''')
patch(r'\section{Methods (numerics)}',r'''\subsection{Which data specify the state at crossing?}
Fix a nonzero axial wave number. The readout
$(\zeta,\dot\zeta)$ has Jacobian determinant $D^2/C$
with respect to $(\zeta,u)$. At a simple zero of $D$, two
states differing by a unit increment of $u$ at fixed $\zeta$
therefore agree in $\dot\zeta$ and $\alpha$ as well.
For their difference, indicated by brackets,
\begin{align}
 [\xi]_* &= 1,\qquad [\dot\alpha]_*=\dot D_*/C_*,\nonumber\\
 [\ddot\zeta]_* &=0,\qquad [\dddot\zeta]_* = 2\dot D_*^2/C_* .
\end{align}
Here the star denotes crossing. These follow by differentiating
the constraints before setting $D=0$. The cubic return has
an isotropic precedent in Eqs.~(14)--(17) of
Ref.~\cite{mironov2018bouncehorndeskigrasymptotics}.

A different datum distinguishes the states immediately.
Let $E_\phi$ be the perturbation of the trace of extrinsic
curvature on a uniform-field slice, with no clock displacement.
Using $D+B=3H-3b/2$ gives
\begin{align}
 E_\phi &= 2\dot\zeta-\xi-3H\alpha \nonumber\\
         &= \Delta\zeta-u-\tfrac32 b\alpha,\\
 L_\phi &\equiv 1+\frac{3bD}{2C},\qquad
 L_\phi u=\left(\Delta+\frac{3bJ}{2C}\right)\zeta-E_\phi .
\end{align}
Thus the determinant for $(\zeta,E_\phi)$ relative to
$(\zeta,u)$ is $-L_\phi$, exactly $-1$ at crossing.
Its value depends on the momentum convention. For the
normalized momentum $\mathsf P/n$ the determinant is
$-w L_\phi$.

The \href{https://github.com/houstongolden/bigbounce/blob/d999d6f47fb7054968a19d2b21d778eb94244aff/research/stewards_validation/manuscript-replay/EXPANSION-READOUT.md}{interval calculation}
encloses $0.99<L_\phi<1.01$ from entry to exit at
$s_b=0$ and separately for
\[
 s_b=1.7725099365127051\times10^{-6}\ \pm\,3\times10^{-22}.
\]
With 192-bit directed rounding, the order-16 integrator
checks $C>0$ and $|3bD/2|<0.01C$ over each accepted
Picard enclosure (2,994 and 2,995 steps, respectively).
The homogeneous background and this determinant are
independent of the two curvature corrections. The inverse
still contains $J$, which depends on wave number. The
determinant alone gives no uniform noise guarantee.
This simultaneous pair of measurements differs from
asking what a single expansion measurement fixes at
another event.

\subsection{Sensitivity to the choice of datum}
The metric amplitude $\zeta$ differs from the perturbation
of the intrinsic Ricci scalar, $R=4q\zeta$ in this gauge.
For a fixed background, fixed field slice and fixed $q>0$, put
\begin{align}
 A_0 &= \Delta[1+3b(D+\Delta)/(2C)],\qquad
 A_1=3bG/(2C),\nonumber\\
 L_\phi u&=(A_0/q+A_1)R/4-E_\phi .
\end{align}
For independent absolute error limits $e_R,e_E$ on these
two real coefficients, the largest possible error in $u$ is
\[
 (|A_0/q+A_1| e_R/4+e_E)/|L_\phi| .
\]
Either sign of each error is allowed. At isotropy $A_0=0$.
At a positive-shear crossing $A_0>0$, so a fixed error in $R$
costs a factor proportional to $1/q$ at long wavelengths.
The formula uses the half-momentum per volume. A timing
error also affects the expansion through the displacement
term in Sec.~V.

Eliminating $u$ gives a second identity,
\begin{equation}
 C L_\phi \alpha=-(\Delta^2+Gq)\zeta-D E_\phi .
\end{equation}
At $D=0$, $G<0$ and nonzero shear, there is one
$q_*=-\Delta^2/G$ for which $\alpha$ and hence
$\delta X=-2X\alpha$ vanish for every axial scalar state.
The \href{https://github.com/houstongolden/bigbounce/blob/355fbe23fe10cc305a5553d0cf6ac44ca603cd20/research/stewards_validation/manuscript-replay/LAPSE-RESPONSE.md}{response checks}
give $10^{11}q_*\in(1.0,1.1)$ for the cubic correction
and $10^{10}q_*\in(1.7,1.8)$ for the mixed correction
on the calibrated shear interval. On the central trajectory
the ratios $K_{\rm in}/|H_{\rm in}|$ are approximately
$0.181$ and $0.740$. This instantaneous zero is distinct
from a two-event response zero. It does not extend to
a finite wave at exact isotropy.

Each mode accumulates
\href{https://github.com/houstongolden/bigbounce/blob/868aa2d7aa2d4c7c86de03263fed343921e4f766/research/stewards_validation/manuscript-replay/AXIAL-PHASE.md}{principal acoustic phase}
$\int c_{\parallel}\sqrt{q}\,dt<1.8\times10^{-5}$
between internal slices, with $c_{\parallel}$ the axial
scalar speed. This supplies no many-cycle preparation.

A short average can separate the lapse and kinetic zeros. Let $Q$
be the squared physical wave number at the original
crossing. For a symmetric box in background time of half-width
$h$, average the lapse row acting on fixed initial data.
At $h=0$ its Jacobian in $Q$ and center time has
determinant $-G\dot D/C^2$ in the crossing basis.
With $\dot D>0$, $C>0$ and $X>0$, each average has a unique nearby zero for small
$h$ with continuous tuning of both parameters.
Weighting by $X$ shifts the kinetic zero's center
relative to the lapse zero by $-h^2\dot X/(3X)+O(h^4)$
and leaves the order-$h^2$ wave shift unchanged
(\href{https://github.com/houstongolden/bigbounce/blob/81c8f820c1eed77bf0c45a4e009bbd0b2fc8de5d/research/stewards_validation/manuscript-replay/WINDOW-FIXED.md}{derivation and checks}).
For $\dot X\ne0$ the two averages therefore cannot
vanish together for every state at one nearby setting
for sufficiently small positive $h$.

\subsection{What an elapsed clock retains}
Synchronize the test clock of Sec.~V at field entry.
Its displacement $T$ obeys $\dot T=-\alpha$ with
zero initial value. For $x=(\zeta,u)^t$, $\dot x=Mx$
and $\alpha=ax$, write $T=r x$ where $r=(R,U)$.
Then $\dot r=-a-rM$. On an equal elapsed-time slice
the transverse amplitude is $Z_\tau=\zeta+pT$.
The longitudinal perturbation drops out of the intrinsic
curvature, giving $\delta{}^{(3)}R_\tau=4qZ_\tau$.
At the tuned crossing $\delta X_\tau=-2X\alpha+\dot X T
=\dot X T$, so
\[
 \det\frac{\partial(Z_\tau,\delta X_\tau)}
               {\partial(\zeta,u)}=\dot X U .
\]
An \href{https://github.com/houstongolden/bigbounce/blob/470ab8638d175559a5950e6350193d26dfe14e9d/research/stewards_validation/manuscript-replay/ELAPSED-SLICE.md}{interval calculation}
bounds this determinant between $0.14$ and $0.36$
for both corrections on the calibrated shear interval.
Reset at crossing instead and $U=0$.
For intrinsic curvature multiply the determinant by $4q$.


\section{Methods (numerics)}''')
patch('at the crossing. The calculation is internal, linear and axial.',
      r'''at the crossing. The missing momentum can be recovered from curvature and normal expansion on a common field slice.
The calculation is internal, linear and axial.''')
# Queue the double-column figure a page before its discussion in REVTeX.
start=tex.index(r'\begin{figure*}')
stop=tex.index(r'\begin{figure}',start)
fig=tex[start:stop]
tex=tex[:start]+tex[stop:]
anchor=r'\subsection{Regular transfer system}'
patch(anchor,fig+anchor)
tex=tex.replace('figure}[t]','figure}[!t]').replace('figure*}[t]','figure*}[!t]').replace('table*}[t]','table*}[!t]')
patch(r'width=0.90\textwidth]{figures/control.pdf}',r'width=0.79\textwidth]{figures/control.pdf}')
i=tex.index(' include the '+r'\texttt{code/}')
j=tex.index(r'\begin{acknowledgments}',i)
source='https://github.com/houstongolden/bigbounce/blob/219f8ab74431bd48f064563f0faeb42e515a1984/research/stewards_validation/bianchi-dhost-axial/'
tex=tex[:i]+(r""" include figures.
The \href{SOURCEresult.json}{principal-symbol screen}
and \href{SOURCEregular-transfer-results.json}{transfer results}
are pinned to commit 219f8ab7 of the
\href{https://github.com/houstongolden/bigbounce}{project repository}.

""").replace('SOURCE',source)+tex[j:]
patch('lists the seven checks in the verification receipt.', 'lists seven baseline checks and a separate comparison of the six clock roots.')
patch(r'\section{Verification}',r'''\paragraph{Which shear calibration?}
The \href{https://github.com/houstongolden/bigbounce/blob/d9cedae641b6a1b7a93b88802d4df1dcd70a25bc/research/stewards_validation/manuscript-replay/AXIAL-CALIBRATION.md}{baseline replay}
uses $s_b\simeq1.7725104203\times10^{-6}$ for the transfer
matrices. Reusing it for the clock calculation instead of the
interval in Sec.~II.D changes the mixed and cubic field roots
to $0.455999$ and $0.382335$ at six decimals. The ordering is
unchanged. Solving the lapse constraint for positive field
velocity at each background evaluation separates the seed
effect (up to $1.25\times10^{-7}$ in $r$) from integration
error. At the baseline seed the projected and refined evolved
backgrounds give roots within $6.5\times10^{-11}$ of each other.

\paragraph{Small shear.}
Let $f_s=3s_{\rm in}^2/\rho_{\rm in}$ and
$\sigma=\operatorname{sgn}(s_{\rm in})\sqrt{f_s}$.
For a smooth family at fixed field endpoints, set
$r^2=a\sigma^2+c\sigma^3+O(\sigma^4)$.
In the entry kernel with unit curvature, the shifted momentum $u-\Delta\zeta$,
lapse and elapsed displacement start at second order in $\sigma$.
The leading exit response is affine in $a$. At third order $c$
multiplies the same slope. The
\href{https://github.com/houstongolden/bigbounce/blob/d9cedae641b6a1b7a93b88802d4df1dcd70a25bc/research/stewards_validation/manuscript-replay/SHEAR-LIMIT.md}{coefficient calculation}
includes the integrated lapse for synchronized probes.
In elapsed, kinetic and field order, the limiting ratios
$r/\sqrt{f_s}$ are approximately $(4.119,4.353,4.583)$ for
the mixed model and $(3.525,3.688,3.842)$ for the cubic model.
The orientation split is $(c/\sqrt a)f_s+O(f_s^2)$.
At $f_s=10^{-5}$ the six numerical splits agree with this
leading prediction to within $1.1\times10^{-5}$ in relative
terms. The local expansion does not imply a finite wave number
at isotropy.

\section{Verification}''')
patch(r'\bibliography{references}',r'''\appendix
\section{Small-shear coefficients for synchronized clocks}
Write $P=u-\Delta\zeta$, distinct from the canonical variable
$\mathsf P$. Substitution of $\dot\Delta=-3H\Delta$ gives
\begin{align}
 C\alpha&=DP-(\Delta^2+Gq)\zeta,\\
 \dot P&=(Fq-3\Delta^2)\zeta+(\Delta^2+Gq)\alpha
 -(3H+\Delta)P .
\end{align}
In the following coefficient equations all background quantities
are isotropic. Define $w_i=|H_i|$, $\dot w=-3Hw$,
$\dot I=w$, $I_i=0$ and $Q=w_i^2(w/w_i)^{2/3}$.
The constraint gives $s_i/|H_i|=\sigma/\sqrt{1+\sigma^2}$.
Mean background corrections start at order two. Thus
$s=w\sigma+O(\sigma^3)$ and $D$ has first variation $-w$.
For unit incoming curvature one has
\begin{align}
 \zeta &= 1+3I\sigma+O(\sigma^2),\\
 q&=Q[a\sigma^2+(c-4Ia)\sigma^3]+O(\sigma^4).
\end{align}
The second equation integrates $\dot q=-2(H+2s)q$.
Temporarily set $c=0$. Subscripts 2 and 3 denote coefficients
of the corresponding powers of $\sigma$. Write
$M=9w^2+GQa$ and $N=FQa-27w^2$. Then
\begin{align}
 C\alpha_2 &= DP_2-M,\\
 C\alpha_3 &= DP_3-wP_2-3IM+4IGQa,\\
 \dot P_2 &= N-3HP_2,\\
 \dot P_3 &= 3IN-4IFQa-3wP_2-3HP_3 .
\end{align}
For elapsed time evolve $\dot T_j=-\alpha_j$ with zero
entry displacement. Define $B_e=3b/2$ at each endpoint,
subtracting $3\dot H y/\dot y$ for the kinetic clock alone.
The product $qT$ starts at fourth order. The entry kernel fixes
$P_2=B_eM/(C+B_eD)$ and $P_3=B_e wP_2/(C+B_eD)$ there.
At exit take $R_j=-P_j-B_e\alpha_j$, adding $3\dot H T_j$
for the elapsed clock only. Solve $R_2(a)=0$.
Restoring $c$ adds $cR_2'(a)$ at third order, hence
$c=-R_3(a)/R_2'(a)$. The computed slopes lie between
$-7.66$ and $-4.85$ in units of $10^{-10}$. This local argument
assumes regular endpoint factors and supplies no uniform
remainder bound at finite shear.

\bibliography{references}''')
files['main.tex']=tex.encode()
epoch=1797062400
archive=dest/'axial-readout-source.tar.gz'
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
pdf=dest/'axial-readout.pdf'
shutil.copyfile(work/'main.pdf',pdf)
assert pdf.read_bytes()==(dest/'source/main.pdf').read_bytes()
for f in (pdf,archive):
    print(hashlib.sha256(f.read_bytes()).hexdigest(),f.name,sep='  ')
