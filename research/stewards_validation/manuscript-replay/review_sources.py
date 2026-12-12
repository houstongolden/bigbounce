"""Freeze and independently rebuild source-only review packets from a verified kit replay."""
from pathlib import Path
import argparse, shutil, gzip, hashlib, io, json, os, re, subprocess, tarfile

if not __debug__:
    raise RuntimeError('Assertions required')
parser=argparse.ArgumentParser()
parser.add_argument('papers',type=Path,help='papers/ produced by referee.py papers')
parser.add_argument('output',type=Path,help='fresh directory')
args=parser.parse_args()
root=Path(__file__).resolve().parent
dest=args.output.resolve()
dest.mkdir()
epoch=1796976082
env=dict(os.environ,SOURCE_DATE_EPOCH=str(epoch),FORCE_SOURCE_DATE='1')
for key in ('TEXINPUTS','BIBINPUTS','BSTINPUTS','TEXMFHOME','TEXMFOUTPUT'):
    env.pop(key,None)
env['TEXMFHOME']=str(dest/'no-user-inputs')
def digest(data):
    return hashlib.sha256(data).hexdigest()

def build(kind,slug):
    src=args.papers/slug
    tex=(src/'main.tex').read_text()
    expected=(root/(kind+'-review.pdf')).read_bytes()
    assert (src/'main.pdf').read_bytes()==expected
    figs=set(re.findall(r'\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}',tex))
    assert figs=={str(f.relative_to(src)) for f in (src/'figures').glob('*.pdf')}
    assert len(figs)==(4 if kind=='axial' else 3)
    assert all(re.fullmatch(r'figures/[a-zA-Z0-9_-]+\.pdf',name) for name in figs)
    files={name:(src/name).read_bytes() for name in sorted(figs|{'main.tex','references.bib','main.bbl'})}
    cited={k.strip() for group in re.findall(r'\\cite\{([^}]+)\}',tex) for k in group.split(',')}
    keys=re.findall(r'\\bibitem\s*\[.*?\]\{([^}]+)\}',files['main.bbl'].decode(),re.S)
    bib=set(re.findall(r'@\w+\s*\{([^,]+),',files['references.bib'].decode()))
    assert cited and cited==set(keys) and len(keys)==len(cited) and cited<=bib
    title=re.search(r'pdftitle=\{([^}]+)\}',tex)[1]
    abstract=tex.split(r'\begin{abstract}')[1].split(r'\end{abstract}')[0]
    abstract=' '.join(abstract.replace('~',' ').replace(r'\%',' percent').split())
    assert title.isascii() and abstract.isascii() and len(abstract)<=1920
    assert 'Review proposal' in tex and 'pending author review' in tex
    archive=dest/(kind+'-review-source.tar.gz')
    with archive.open('xb') as output, gzip.GzipFile(filename='',fileobj=output,mode='wb',mtime=0) as stream:
        with tarfile.open(fileobj=stream,mode='w',format=tarfile.USTAR_FORMAT) as tar:
            for name,data in files.items():
                info=tarfile.TarInfo(name)
                info.size=len(data)
                info.mtime=epoch
                tar.addfile(info,io.BytesIO(data))
    work=dest/kind
    work.mkdir()
    with tarfile.open(archive) as tar:
        assert tar.getnames()==list(files) and all(m.isfile() for m in tar)
        tar.extractall(work,filter='data')
    for n in range(3):
        with (work/f'pass-{n}.txt').open('wb') as log:
            subprocess.run(['pdflatex','-no-shell-escape','-halt-on-error','-interaction=nonstopmode',
                            '-recorder','main.tex'],cwd=work,env=env,stdout=log,check=True)
    log=(work/'main.log').read_text()
    assert not re.search(r'Overfull|undefined|multiply defined|^!|Token not allowed',log,re.M)
    assert (work/'main.pdf').read_bytes()==expected
    assert all((work/name).read_bytes()==data for name,data in files.items())
    inputs={Path(line[6:]) for line in (work/'main.fls').read_text().splitlines()
            if line.startswith('INPUT ')}
    local={str(f) for f in inputs if not f.is_absolute()}
    assert local-{'main.aux','main.out','references.bib'}==figs|{'main.tex','main.bbl'}
    for path in inputs:
        if path.is_absolute():
            assert not path.is_relative_to(Path.home()),path
    bibliography=dest/(kind+'-bibtex')
    bibliography.mkdir()
    for name in ['main.aux','mainNotes.bib','references.bib']:
        shutil.copyfile(work/name,bibliography/name)
    with (bibliography/'bibtex.txt').open('wb') as log_file:
        subprocess.run(['bibtex','main'],cwd=bibliography,env=env,stdout=log_file,check=True)
    assert (bibliography/'main.bbl').read_bytes()==files['main.bbl']
    print(kind,len(files),'members',len(cited),'citations',len(abstract),'abstract characters',flush=True)
    return dict(title=title,abstract=abstract,author=re.findall(r'\\author\{([^}]+)\}',tex),
                affiliation=re.findall(r'\\affiliation\{([^}]+)\}',tex),citation_keys=sorted(cited),bbl_regenerated=True,
                source_sha256=digest(archive.read_bytes()),pdf_sha256=digest(expected),
                members={name:digest(data) for name,data in files.items()},
                float_warnings=[line for line in log.splitlines() if 'stuck' in line])

record={'status':'Author review only. No approval or submission.',
        'kit_sha256':digest((root/'bigbounce-review.zip').read_bytes()),
        'toolchain':subprocess.check_output(['pdflatex','--version'],text=True).splitlines()[0]}
for kind,slug in [('axial','axial-constraint-transfer'),('cubic','cubic-boundary-response')]:
    record[kind]=build(kind,slug)
(dest/'review-sources.json').write_text(json.dumps(record,indent=2)+'\n')
