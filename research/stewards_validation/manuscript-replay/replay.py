"""Rebuild two immutable #44 source bundles and compare their rendered pages."""
import hashlib, json, os, re, subprocess, tarfile, tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
if not __debug__: raise RuntimeError('enable assertions')
base=Path(__file__).resolve().parent
repo=base.parents[2]
pin='7198aeb0a22228c76333c3e62c6cb852f2b0ba1c'
import sys
from check_pdf import normalize
out=Path(tempfile.mkdtemp(prefix='isolated-',dir=Path(sys.argv[1]).resolve()))
print(out,flush=True)
def run(*args,cwd=out):
    return subprocess.check_output(args,cwd=cwd,stderr=subprocess.STDOUT)
def sha(data):return hashlib.sha256(data).hexdigest()
os.environ.update(SOURCE_DATE_EPOCH='1796976082',FORCE_SOURCE_DATE='1',TZ='America/Los_Angeles',TEXINPUTS='.:')
report={}
urls=set()
for slug in ['axial-constraint-transfer','cubic-boundary-response']:
    def blob(name):return run('git','show',f'{pin}:papers/{slug}/{name}',cwd=repo)
    work=out/slug
    work.mkdir()
    orig=blob('main.pdf')
    (work/'pinned.pdf').write_bytes(orig)
    data=blob('arxiv-submission.tar.gz')
    archive=work/'source.tar.gz'
    archive.write_bytes(data)
    build=work/'build'
    build.mkdir()
    with tarfile.open(archive) as f:
        assert all(m.isfile() and re.fullmatch(r'main\.(tex|bbl)|references\.bib|figures/[\w-]+\.pdf',m.name) for m in f)
        f.extractall(build,filter='data')
    bbl=(build/'main.bbl').read_bytes()
    for k in range(3):
        result=run('pdflatex','-no-shell-escape','-halt-on-error','-interaction=nonstopmode','-recorder','main.tex',cwd=build)
        (work/f'pass{k}.txt').write_bytes(result)
    log=(build/'main.log').read_text()
    assert not re.search(r'^!|undefined|Rerun to get|multiply defined',log,re.M|re.I)
    inputs={line[6:] for line in (build/'main.fls').read_text().splitlines() if line.startswith('INPUT ')}
    assert not any('/Code/' in name and not name.startswith(str(build)+'/') for name in inputs)
    bib=work/'bib'
    bib.mkdir()
    for name in ('main.aux','mainNotes.bib','references.bib'):
        if (build/name).exists():(bib/name).write_bytes((build/name).read_bytes())
    (work/'bibtex.txt').write_bytes(run('bibtex','main',cwd=bib))
    bib_match=bbl==(bib/'main.bbl').read_bytes()
    pdf=build/'main.pdf'
    pages=[]
    texts=[]
    for src,label in [(pdf,'rebuilt'),(work/'pinned.pdf','pinned')]:
        run('pdftoppm','-png','-r','110',src,label,cwd=work)
        pages.append([sha(p.read_bytes()) for p in sorted(work.glob(label+'-*.png'))])
        texts.append(run('pdftotext','-layout',src,'-'))
    assert pages[0] and len(pages[0])==len(pages[1])
    links=set(re.findall('https?://[^\\s]+',run('pdfinfo','-url',pdf).decode()))
    urls.update(links)
    tex=(build/'main.tex').read_text()
    flags=[l for l in tex.splitlines() if re.search(r'\\texttt\{[^}]*[/\\]|\\date\{.{60}|\\begin\{center\}',l)]
    row=dict(archive=sha(data),pinned=sha(orig),rebuilt=sha(pdf.read_bytes()),bblIdentical=bib_match,
             pixelMatches=[a==b for a,b in zip(*pages)],rendered=pages[0],textIdentical=texts[0]==texts[1],
             overflow=[l for l in log.splitlines() if 'Overfull' in l],sourceFlags=flags,links=sorted(links))
    print(slug, 'pages',len(pages[0]),'normalized PDF, render and BBL agree',flush=True)
    assert normalize(orig)==normalize(pdf.read_bytes())
    row['normalizedEquivalent']=True
    assert bib_match and all(row['pixelMatches']) and row['textIdentical'] and not row['overflow']
    report[slug]=row
def resolve(url):
    return url,run('curl','-L','-sS','--max-time','25','-o','/dev/null','-w','%{http_code} %{url_effective}',url).decode()
with ThreadPoolExecutor(4) as pool:report['links']=dict(pool.map(resolve,sorted(urls)))
(out/'receipt.json').write_text(json.dumps(report,indent=2))
print('links',len(report['links']),all(v.startswith('200 ') for v in report['links'].values()))

assert len(urls)==11 and all(v.startswith('200 ') for v in report['links'].values())
