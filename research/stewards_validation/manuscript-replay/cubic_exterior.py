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
tex=tex.replace('How much of a cubic curvature signal is inherited?', 'How does preparation affect a cubic curvature harmonic?')
i=tex.index(r'\begin{abstract}')
j=tex.index(r'\end{abstract}',i)
tex=tex[:i]+r'''\begin{abstract}
We compare the third harmonic of an intrinsic curvature difference in a reconstructed Bianchi~I bounce. Two histories share the same linear tensor wave, incoming harmonic and field derivative. These conditions leave a scalar pair free. In one example removing the scalar second harmonic and compensating the tensor data changes the exit coefficient by $4.7071\times10^{-10}$, or 0.241 parts per million. For the selected wave, resetting all higher orders changes the field-slice exit coefficient by a factor of 446.6, but 99.9973\% of the gap is present at the reset. A phase scan shows why relative changes alone can mislead near a zero. On a modified contracting background we quantify the sensitivity of this coefficient to coordinated errors in the reconstructed data. The numerical results concern a specified perturbative truncation. They do not select a cosmological state or predict an observation.
'''+tex[j:]
patch('The middle columns give the carried exit coefficient',r'''This finer test uses offsets one thousand times smaller than the example in the text. The middle columns give the carried exit coefficient''')
patch('We selected it for a large relative response at the reference exit.',r'''We selected it for a large relative response at the reference exit. It lies about $0.0039$ radians from the carried zero near $0.608995$. The ratio here is sensitive to that nearby zero. We also compare absolute differences.''')
patch(r'In the shifted phase scan, subtracting full solutions and evolving the difference directly agreed to within $2.3\times10^{-14}$ in absolute terms. Their largest relative discrepancy was $0.386\%$, at the zero-field restart.',r'''The shifted phase scan compares subtraction of full solutions with direct difference evolution. Its largest absolute discrepancy, $2.27\times10^{-14}$, occurs at the reference restart. The largest relative discrepancy, $0.386\%$, occurs in the zero-field restart scan, whose maximum absolute discrepancy is $1.96\times10^{-14}$. These are maxima over phases, distinct from the selected-wave response in Sec.~V.''')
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
A \href{https://github.com/houstongolden/bigbounce/blob/5e6de5f81d5c7fdf285bd86f3f92b07f42684e61/research/stewards_validation/manuscript-replay/BRIDGE-ADJOINT.md}{backward adjoint check}
propagates the exit derivative and state with 128-bit
arithmetic on the same double-precision background.
After mesh refinement all eight gains agree with the
forward calculation within $4.4\times10^{-9}$ relative.
This tests the numerical gain only. The early state map
has a coordinate-dependent condition number near
$2.2\times10^8$ in the stated units.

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
patch(r'\section{Verification}',r'''\section{Verification}

\paragraph{A standing wave in general relativity.}
We adapt the \href{https://arxiv.org/abs/gr-qc/9701019}{polarized Gowdy benchmark}
by adding a massless scalar. In areal time $\tau$ the tensor is
$\varepsilon A\cos(kz)$ with $A=J_0(k\tau)+bY_0(k\tau)$.
Even this single mode acquires a third harmonic at equal proper distances.
Take $\phi=c[\log\tau-\varepsilon^2 d\cos(2kz)]$ with
$d=0$ or $0.23J_0(2k\tau)$. Let $n=c^2/2-1/4$ be the background
axial exponent. At the background time of each scalar slice, primes
denote areal derivatives. The normalized axial length density has
second harmonic $M=\tau AA'/2+(n-c^2)d$. The time displacement
and spatial relabeling then give
\begin{equation}
 Z=d/2,\qquad a_3=\tau A'd/2-AM/4 .
\end{equation}
Across both clocks, twelve expanding or contracting cases each,
the evolved $\mathcal R_3$ agrees with $9a_3+Ad$ to within
$8.6\times10^{-12}$ in absolute units. A separate
\href{https://github.com/houstongolden/bigbounce/blob/6163cee51c7b350b3cb99d03627e419f57ef936c/research/stewards_validation/manuscript-replay/GOWDY-CLOCK.md}{projection on the exact slices}
recovers the two terms individually within $3.5\times10^{-8}$
after amplitude extrapolation at three points. This checks the area
coupling in general relativity. Neither background crosses a bounce.

\paragraph{Numerical consistency.}''')
patch('or 0.241 parts per million.',r'''or $+0.241$ parts per million relative to the carried value. Measuring the same two histories on exit slices with uniform transverse orbit area instead gives $-8.84\%$. The close agreement depends on which events are compared.''')
patch(r'\section{Verification}',r'''\subsection{Changing the exit surface}
Keep the initial matching on the field slice. At exit displace the surface
along the background normal by $\varepsilon^2 T\cos(2u)$, keeping
the homogeneous time label fixed. Here $u$ is the original proper phase.
The transverse log-scale mode becomes $Z+pT$. Since the transverse
expansion $p$ is nonzero at exit, $T=-Z/p$ removes the area modulation.
The axial expansion $\ell$ changes the proper phase to
$u+\varepsilon^2\ell T\sin(2u)/2$ at this order. The squared slope
of the surface enters the induced metric only at fourth order.
Evaluating the wave at the displaced time and inverting the phase
map gives, with $v$ the proper-time derivative of $A$,
\begin{equation}
 \mathcal R_{3,\mathrm{area}}=9[a_3+T(v/2-\ell A/4)] .
\end{equation}
The \href{https://github.com/houstongolden/bigbounce/blob/642c022b1f6e8d4e0eb8fa9586a025def31740a6/research/stewards_validation/manuscript-replay/AREA-CLOCK.md}{two-solver comparison}
gives $0.002142697$ for the carried history and $0.001953319$
for the compensated one. Their respective displacement coefficients
are $-2.30737$ and $-0.005184$. The compensated minus carried
contrast is now $-1.89378\times10^{-4}$. In contrast the uncompensated
carry/reset ratio moves only from 446.58 to 446.45. This test changes
the events sampled on each history. It requires no global area clock.

\section{Verification}
A symbolic variation of the restricted axial action in the linked
calculation reproduces the scalar momentum, lapse, shift and force
equations. The Hessian in scalar velocity, lapse and shift divergence
has determinant $-C$ in the mode normalization used there.''')
patch('Matching the incoming harmonic and slope leaves the scalar pair free.',
      r'''Matching the incoming harmonic and slope leaves the scalar pair free. The compensated example agrees closely on field slices yet differs by $8.84\%$ on slices with uniform transverse area through second order. The choice of clock matters even away from a zero of the carried coefficient.''')
patch('The close agreement depends on which events are compared.',r'''On slices of uniform scalar-flow expansion even the uncompensated reset coefficient changes sign. The comparison depends on which events are sampled.''')
patch('the events sampled on each history. It requires no global area clock.',r'''the events sampled on each history. It requires no global area clock.

For a scalar $Q$ with second harmonic $q$ and nonzero background
proper-time derivative $\dot Q$, use $T=-q/\dot Q$. Then
\begin{align}
 S&=9v/2-9\ell A/4+2pA,\\
 \mathcal R_{3,Q}&=\mathcal R_3-Sq/\dot Q.
\end{align}
An intermediate displacement $d$ adds $Sd$ to the curvature and
$\dot Qd$ to the clock perturbation. These cancel for a fixed choice
of $Q$. Changing $Q$ changes the measurement.
For kinetic density $X$ the displacement is $y\alpha_2/\dot y$,
where $y=\dot\phi$. For the expansion $\Theta$ of the scalar flow it is
$-(2\dot Z-\xi_2-3H\alpha_2)/(3\dot H)$, with $\xi_2$ the shift
divergence coefficient. We evaluate the original flow on the new
surface. Both derivatives are nonzero locally at exit.

\begin{table}[!t]
\caption{Exit coefficients in units of $10^{-3}$ for the same initial
data. The last column uses the compensated preparation.}
\label{tab:clocks}
\centering
\begin{tabular}{lrrr}
\hline
Uniform quantity & Carried & Reset & Compensated\\
\hline
Field & 1.95289225 & 0.00437299 & 1.95289272\\
Orbit area & 2.14269685 & 0.00479939 & 1.95331912\\
Kinetic density & 1.95288627 & 0.00436693 & 1.95288666\\
Flow expansion & 1.78376974 & $-0.16728779$ & 1.78123194\\
\hline
\end{tabular}
\end{table}

Table~\ref{tab:clocks} shows a sign reversal in the reset column.
The signed carry/reset ratio is $-10.66$ for uniform expansion.
A \href{https://github.com/houstongolden/bigbounce/blob/fc982cff435d2fbe8ac3308c3b1510a0673b09d6/research/stewards_validation/manuscript-replay/CLOCK-GRAPH.md}{direct level-set projection}
on the same truncated evolutions agrees within $2.5\times10^{-11}$
after extrapolation. This is a local geometric test. Related work
on \href{https://arxiv.org/abs/0909.0942}{third-order transformations},
\href{https://arxiv.org/abs/2012.14016}{induced wave spectra}
and \href{https://arxiv.org/abs/2303.16218}{relational observables}
provides context. Here we compare a particular intrinsic harmonic
across preparations. We infer no detector signal.''')
phase_pdf=(root/'clock-phase.pdf').read_bytes()
assert hashlib.sha256(phase_pdf).hexdigest()=='442d8d36a337ef13a7ca61715b1a32e706e189d59135626248a84ce9c0b36bf4'
files['figures/clock-phase.pdf']=phase_pdf
patch('On slices of uniform scalar-flow expansion even the uncompensated reset coefficient changes sign.',
      r'''If we instead reset all higher orders, the exit coefficient has opposite signs on uniform field and uniform scalar-flow expansion slices over $83.19\%$ of the equal-energy phase circle at the reference wavenumber.''')
patch(r'\section{Verification}',r'''\begin{figure*}[!t]
\centering
\includegraphics[width=0.88\textwidth]{figures/clock-phase.pdf}
\caption{The same reset histories measured on two exit surfaces.
The vertical scales differ by a factor of 100. Shading marks
opposite signs. The narrow interval of agreement near
$\theta=0.60752$ radians is below the line width.}
\label{fig:clocks}
\end{figure*}
\paragraph{Extent of the reversal.}
For the reset data the displacement is quadratic in the initial
wave and $S$ is linear. Thus the exit coefficient on each slice
remains a homogeneous cubic in $\cos\theta,\sin\theta$.
We fit its four coefficients at angles separated by $\pi/4$,
partition $[0,\pi)$ at the real zeros of both cubics and compare
signs on each interval. The other half circle reverses both signs.
A second solver with angles shifted by $0.17$ radians gives the
same fractions to eight decimal places. The full system confirms
the reduced calculation at all seven interval midpoints.

The shaded intervals in Fig.~\ref{fig:clocks} cover $83.19\%$
of the phase circle and contain $97.01\%$ of the phase integral
of the squared field-slice coefficient. The effect thus extends
well beyond small denominators. Across
\href{https://github.com/houstongolden/bigbounce/blob/1fc79c23676d1f7c23db7cbff60614230e6dfdc6/research/stewards_validation/manuscript-replay/CLOCK-PHASE.md}{nine sampled wavenumbers}
from one quarter to four times the reference value, the angular
fraction ranges from $62.89\%$ to $95.39\%$. These lengths describe
the chosen phase parameterization. We assume no population distribution.

\section{Verification}''')
epoch_pdf=(root/'clock-epoch.pdf').read_bytes()
assert hashlib.sha256(epoch_pdf).hexdigest()=='cbefa7087fd9221257d84e6f49209b87a5ffc29011d98bef8dc1edea57eba7a7'
files['figures/clock-epoch.pdf']=epoch_pdf
patch('of the equal-energy phase circle at the reference wavenumber.',
      r'''of the equal-energy phase circle at the reference exit. At the same background expansion on its rising branch the fraction is $15.05\%$. The perturbative expansion clock fails at the intervening maximum.''')
patch(r'\section{Verification}',r'''\begin{figure*}[!t]
\centering
\includegraphics[width=.97\textwidth]{figures/clock-epoch.pdf}
\caption{Both marked epochs have positive and equal $H$. Left,
the rise and fall around the maximum. Right, the phase fraction
for which the two reset measurements have opposite signs. The
dotted line marks the failure of the linear clock displacement.
No value is assigned there.}
\label{fig:epoch}
\end{figure*}

\paragraph{Which branch of the clock?}
Figure~\ref{fig:epoch} distinguishes two epochs with the same
background expansion. At $\phi=0.09167623$ the opposite-sign
fraction is $15.05\%$. The reference exit at $\phi=0.09314316$
lies on the falling branch. To understand the difference, write
\begin{equation}
 3\dot H\,\mathcal R_{3,\Theta}=3\dot H\,\mathcal R_3-Sq,
 \qquad q=2\dot Z-\xi_2-3H\alpha_2 .
\end{equation}
At the intervening maximum $\phi\simeq0.09234024$ the right
side is $8.63\times10^{-11}$ for the reference wave. The
displacement has a pole. This accounts for complementary
one-sided phase fractions of $16.31\%$ and $83.69\%$ in the
cubic limit. The pole gives no evidence for an instability of
the evolution. A separate zero at $\phi\simeq0.159756$ for the
reference wave occurs with $\dot H$ nonzero.

A \href{https://github.com/houstongolden/bigbounce/blob/4b6f3b6da72329dbb5f834074499f1498464174f/research/stewards_validation/manuscript-replay/CLOCK-EPOCH.md}{two-branch check}
solves $3[H(t)-H_{\rm exit}]+\varepsilon^2q(t)\cos(2u)=0$
without linearizing the time shift. The projected coefficients
divided by $\varepsilon^3$ differ from their cubic limits by
$0.73\%$ and $0.10\%$ at $\varepsilon=0.01$ on the rising and
falling branches. At $0.1$ the differences reach $81\%$ and
$13\%$. This diagnostic retains the clock's second harmonic
and omits homogeneous shifts and higher dynamical orders.
It supplies no physical amplitude bound.

\section{Verification}''')
anchor = 'The contrast survives removing the denominator.'
patch(anchor,r'''How much of this difference is fixed? At the reference exit write
$Q_{\rm exp}-Q_{\rm kin}=a\sigma+b_*\sigma^2+\cdots$.
Table~\ref{tab:histories} fixes $a\simeq0.143458$.
At the cut we retain the carried fourth-order means and fifth-order tensor pairs in modes one and five, then rematch the third curvature pair through seventh order.
Copying the carried sixth-order scalar pairs in modes two and four gives $b_*\simeq0.001301$.
Instead, in those modes we match the sixth-order area and kinetic coefficients to the carried values for one alternative and the area and expansion coefficients for the other.
Reconstructing both early states and evolving forward without a reset gives $b_*\simeq-0.023314$.
Even for fixed histories, $\tau=\sigma+\kappa\sigma^2$ replaces $b_*$ by $b_*-\kappa a$.

For the recorded seventh-order exit pairs,
$Q_{\rm kin}<Q(0)<Q_{\rm exp}$ throughout $0<\varepsilon\le0.2$.
This holds along the entire segment between the two sixth-order prescriptions.
Indeed the seventh-order rows depend affinely on the cut data.
In the \href{https://github.com/houstongolden/bigbounce/blob/c848ea6bf27cdc1a15ae24c3dcd267a0ef9469b4/research/stewards_validation/manuscript-replay/PHYSICAL-EXIT.md}{interpolation check}, the seventh-order contribution changes
$(\|\mathbf m-\mathbf c\|^2-Q(0)^2\|\mathbf c\|^2)/\sigma$
by at most $2.85\times10^{-11}$ in magnitude, below the smaller quintic margin $4.57\times10^{-11}$.
This checks the truncated pairs at the selected phase. We have no nonlinear remainder bound.

'''+anchor)
# Queue the first clock plot before the single-column clock table.
start = tex.index(r'\begin{figure*}',tex.index(r'\subsection{Changing the exit surface}'))
stop = tex.index(r'\end{figure*}',start)+len(r'\end{figure*}')
plot = tex[start:stop]
tex = tex[:start]+tex[stop:]
target = tex.index(r'\begin{table}',tex.index(r'\subsection{Changing the exit surface}'))
tex = tex[:target]+plot+'\n'+tex[target:]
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
