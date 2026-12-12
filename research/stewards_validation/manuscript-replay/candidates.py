"""Render proposals in a fresh directory. Never edit the manuscript checkout."""
import difflib
import os
import re
import subprocess
from pinned_input import read
import sys
import tarfile
from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

if not __debug__:
    raise RuntimeError('Assertions required')
os.environ['SOURCE_DATE_EPOCH'] = '1796976082'
os.environ['FORCE_SOURCE_DATE'] = '1'
mpl.rcParams.update({'font.size':9,'pdf.fonttype':42,'axes.spines.top':False,
                     'axes.spines.right':False,'axes.spines.left':False,
                     'axes.spines.bottom':False,'text.color':'#142434',
                     'axes.labelcolor':'#142434','xtick.color':'#334656',
                     'ytick.color':'#142434','ytick.major.size':0})
BLUE,RED = '#155779','#ac421e'
pin='7198aeb0a22228c76333c3e62c6cb852f2b0ba1c'
axial='8a2f8f25c8fc4d68ac7bdcfdccf071020a7d0d60'
cubic='190a13522684c3ae56db82bf087698e926ee631a'
src=Path(__file__).resolve().parent
dest=Path(sys.argv[1]).resolve()
dest.mkdir()
def get(ref,name):
    return read(ref,'research/stewards_validation/'+name).decode()

def figure(path,linear):
    fig,ax=plt.subplots(figsize=(6.85,2.47 if linear else 2.06))
    fig.subplots_adjust(left=.285,right=.955,bottom=.24 if linear else .27,top=.84 if linear else .82)
    ax.set_axisbelow(True)
    ax.grid(axis='x',color='#dfe6eb',lw=.6)
    if linear:
        rows=[l.split('|') for l in get(axial,'axial-expansion-bracket/MANUSCRIPT.md').splitlines()
              if re.match(r'^\| (Field|Kinetic) → ',l)]
        assert len(rows)==5
        labels=[l[1].strip() for l in rows]
        a,b=np.array([[float(r[2]),float(r[3])] for r in rows]).T
        y=np.arange(5)
        ax.set(xlim=(.326,.49),ylim=(4.55,-.55),yticks=y,yticklabels=labels,
               xlabel='Physical entry wavenumber / |entry Hubble rate|')
        for values,col,mark,name,side in [(a,BLUE,'o','Mixed',1),(b,RED,'s','Cubic',-1)]:
            ax.scatter(values,y,s=28,color=col,marker=mark,label=name)
            for i,v in enumerate(values):
                ax.text(v+.004*side,i,f'{v:.4f}',ha='left' if side==1 else 'right',va='center',fontsize=8)
        ax.legend(frameon=False,ncol=2,loc='lower left',bbox_to_anchor=(0,1),borderaxespad=0)
        ax.text(-.04,1.09,'Entry → exit',ha='right',transform=ax.transAxes,weight='bold')
    else:
        lines=get(cubic,'cubic-clock-persistence/matched-curvature.txt').split('Radau')[0].splitlines()
        keys=['carry','tensor','scalar','reset','match_pair']
        data=np.array([[float(v) for v in next(l for l in lines if l.startswith(k+' ')).split()[1:]] for k in keys])*1000
        np.testing.assert_allclose(data[:,:2].sum(axis=1),data[:,2])
        y=np.arange(5)
        ax.set(xlim=(0,2.42),ylim=(4.55,-.55),yticks=y,
               yticklabels=['Carry full state','Clear tensor pair','Clear scalar pair','Clear all higher data','Match value and slope'],
               xlabel=r'Exit curvature coefficient  $10^3\,\mathcal{R}_3$')
        ax.barh(y,data[:,0],.52,color=BLUE,label=r'$9a_3$')
        ax.barh(y,data[:,1],.52,left=data[:,0],color=RED,hatch='///',edgecolor='white',linewidth=0,label=r'$2AZ$')
        ax.set_xticks([0,.5,1,1.5,2])
        for i,v in enumerate(data[:,2]):
            ax.text(v+.035,i,f'{v:.5f}',va='center',fontsize=8)
        ax.legend(frameon=False,ncol=2,loc='lower left',bbox_to_anchor=(0,1),borderaxespad=0)
        ax.text(-.04,1.09,'Restart choice',ha='right',transform=ax.transAxes,weight='bold')
    fig.savefig(path)
    plt.close(fig)

for slug,linear in [('axial-constraint-transfer',True),('cubic-boundary-response',False)]:
    build=dest/slug
    build.mkdir()
    archive=read(pin,'papers/'+slug+'/arxiv-submission.tar.gz')
    import io
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        tar.extractall(build,filter='data')
    original=(build/'main.tex').read_text()
    kind='axial' if linear else 'cubic'
    title,abstract,section=(src/(kind+'.tex.in')).read_text().strip().split('\n%%\n')
    plain=title.replace(r'\\','')
    title=r'\texorpdfstring{'+title+'}{'+plain+'}'
    original_header=r'\begin{document}'
    meta=r'\hypersetup{pdftitle={'+plain+r'},pdfauthor={Houston Golden},pdfsubject={Research proposal pending author review}}'
    text=re.sub(r'\\title\{.*?\}\n',lambda m:r'\title{'+title+'}\n',original,count=1)
    text=text.replace(original_header,meta+'\n'+original_header+'\n'+r'\raggedbottom')
    text=text.replace(r'\date{\today}','').replace(r'\begin{abstract}',r'\date{Review proposal --- December 11, 2026}'+'\n'+r'\begin{abstract}')
    text=re.sub(r'(?s)\\begin\{abstract\}.*?\\end\{abstract\}',lambda m:r'\begin{abstract}'+'\n'+abstract+'\n'+r'\end{abstract}',text)
    text=text.replace(r'\section{Verification}',section+'\n\n'+r'\section{Verification}')
    text=re.sub(r'(?s)\\begin\{acknowledgments\}.*?\\end\{acknowledgments\}',lambda m:r"""\begin{acknowledgments}
AI assistants helped derive, code, test, draft and critique the extension.
The calculations share assumptions and a development workflow.
Independent replication and author review remain open.
\end{acknowledgments}""",text)
    if linear:
        text=text.replace('Evidence is bounded to the stated background, correction choices, time interval and four wavenumbers; the independent integration shares the source background integrator.', 'The baseline matrices cover four wavenumbers and share a background integrator in the replay. The separate clock calculation covers a continuous band for its own calibration.')
    if not linear:
        old='The first-order trajectory is held fixed in all transport and cubic displacement controls.'
        assert text.count(old)==1
        text=text.replace(old,'Each comparison uses the same first-order trajectory for both preparations. Only the phase scan in Sec.~V varies this trajectory between comparisons.')
        text=text.replace(r'\begin{figure}[t]',r'\begin{figure}[tbp]').replace(r'\begin{table}[b]',r'\begin{table}[tbp]')
        text=text.replace(r'\section{Conclusions}',r'''\paragraph{Relation to earlier calculations.}
\href{https://arxiv.org/abs/1308.3044}{Xue et al.} already tracked higher Fourier modes of integrated expansion through a simulated bounce. Our test concerns the dependence of a projected intrinsic curvature response on the preparation. The matching conditions studied by \href{https://arxiv.org/abs/0907.3618}{Arroja et al.} for second-order tensors and by \href{https://arxiv.org/abs/1401.1045}{Nishi et al.} for linear perturbations in Horndeski theory concern transitions. Here a fixed field slice labels alternative solutions. Matching two projections does not impose the junction conditions of a transition.

\section{Conclusions}''')
        i=text.index(r'\section{Conclusions}')
        j=text.index(r'\begin{acknowledgments}',i)
        text=text[:i]+r"""\section{Conclusions}
Matching the incoming harmonic and slope leaves the scalar pair free.
Two preparations can then agree in exit value while differing in exit slope.
A continuous splice would also require equal transverse orbit area, which the compensated reset fails to preserve for the wave in Table~\ref{tab:histories}. The sign contrast in that table compares distinct uninterrupted solutions in the retained system.
The three phase crossings illustrate a different ambiguity. A small absolute change in the third harmonic can dominate a nearly vanishing carried signal. For comparisons across initial waves we therefore report both coefficients before forming a ratio.

In the shifted phase scan, subtracting full solutions and evolving the difference directly agreed to within $2.3\times10^{-14}$ in absolute terms. Their largest relative discrepancy was $0.386\%$, at the zero-field restart. This is a comparison of numerical methods, not a bound on the physical effect.

\section*{Data and code availability}
The \href{https://github.com/houstongolden/bigbounce/tree/7a283bbc921a310ec049198cfea70a91931e6537/papers/cubic-boundary-response}{baseline code and data} include the verification scripts and figures.
Hashes in \path{data/results.json} identify the \href{https://github.com/houstongolden/bigbounce/tree/219f8ab74431bd48f064563f0faeb42e515a1984/research/stewards_validation/bianchi-dhost-axial}{upstream inputs}. The matched control is linked in Sec.~V.

"""+text[j:]
    marker=r'\end{tabular}'
    index=text.rindex(marker)
    row=(r"""Reference clock roots & six matched intervals overlap & Arb and MPFR agree at six decimals (Sec.~V)\\
""" if linear else r"""Matched initial data & PASS & Direct differences agree with full shots within $8\times10^{-14}$ in exit value (Sec.~V)\\
""")
    text=text[:index]+row+text[index:]
    text=text.replace('summarized from','from').replace('Verification checks from','Baseline checks from').replace('Verification checks, from','Baseline checks from')
    text=text.replace(r'\texttt{data/verification.json}.}\label{tab:ver}',r'\texttt{data/verification.json} and new clock test.}\label{tab:ver}')
    text=text.replace(r'\caption{Baseline checks from \texttt{data/verification.json}.}',r'\caption{Baseline checks from \texttt{data/verification.json} and the matched control.}')
    assert text.count('Review proposal')==text.count(section)==1
    (build/'main.tex').write_text(text)
    (dest/(kind+'.diff')).write_text(''.join(difflib.unified_diff(original.splitlines(True),text.splitlines(True),fromfile='original/main.tex',tofile='proposed/main.tex')))
    figure(build/'figures/control.pdf',linear)
    for k in range(3):
        with (build/f'pass{k}.txt').open('wb') as log:
            subprocess.run(['pdflatex','-halt-on-error','-no-shell-escape','-interaction=nonstopmode','main.tex'],cwd=build,stdout=log,check=True)
    log=(build/'main.log').read_text()
    print(kind,[l for l in log.splitlines() if re.search('Overfull|undefined|multiply defined|^!',l)],flush=True)
    subprocess.run(['pdftoppm','-r','110','-png','main.pdf','page'],cwd=build,check=True)
    assert not re.search(r'Overfull|undefined|multiply defined|^!|Token not allowed',log,re.M)
    subprocess.run(['pdftoppm','-r','52','-png','main.pdf','small'],cwd=build,check=True)
