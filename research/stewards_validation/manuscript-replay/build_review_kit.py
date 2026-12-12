"""Assemble an offline, selective referee kit from the exact review pair."""
import hashlib,io,re,subprocess,sys,tarfile,zipfile
from pathlib import Path
if not __debug__: raise RuntimeError('enable assertions')
root=Path(__file__).resolve().parent
repo=root.parents[2]
dest=Path(sys.argv[1]).resolve()
dest.mkdir()
out=dest/'review'
out.mkdir()
def put(name,data):
    p=out/name
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_bytes(data)
def digest(data):
    return hashlib.sha256(data).hexdigest()
for paper in ('axial-readout','cubic-exterior'):
    for line in (root/(paper+'.sha256')).read_text().splitlines():
        sha,name=line.split()
        blob=(root/name).read_bytes()
        assert digest(blob)==sha
        put('papers/'+name,blob)
    with tarfile.open(out/'papers'/(paper+'-source.tar.gz')) as f:
        members=f.getmembers()
        assert all(x.isfile() and re.fullmatch(r'main\.(tex|bbl)|references\.bib|figures/[\w.-]+\.pdf',x.name) for x in members)
        tex=f.extractfile('main.tex').read().decode()
        figures=set(re.findall(r'\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}',tex))
        assert len(figures)==(4 if paper=='axial-readout' else 5)
        assert set(f.getnames())==figures|{'main.tex','main.bbl','references.bib'}
        abstract=' '.join(tex.split(r'\begin{abstract}')[1].split(r'\end{abstract}')[0].split()).replace('~',' ')
        abstract=re.sub(r'\$([+-]?[0-9.]+)\\%\$',r'\1%',abstract).replace(r'\%','%')
        title=re.search(r'pdftitle=\{([^}]+)',tex)[1]
        assert abstract.isascii() and title.isascii() and len(abstract)<=1920
        print(paper,len(abstract),len(figures),flush=True)
        put('papers/'+paper+'-metadata.txt',('DRAFT FOR AUTHOR REVIEW\n\n'+title+'\n\nHouston Golden\n\n'+abstract+'\n').encode())
put('review_shear.sh',(root/'review_shear.sh').read_bytes())
for f in 'axial_calibration.py calibration_replay.py shear_limit.py axial-calibration.txt calibration-replay.txt shear-limit.txt direction_adm.py expansion_readout.py expansion-readout.txt expansion-guard.txt'.split():
    put('axial/'+f,(root/f).read_bytes())
for f in 'mpfr_check.cpp mpfr-output.txt'.split():
    put('axial/'+f,(root.parent/'axial-expansion-bracket'/f).read_bytes())
base=(out/'axial/mpfr_check.cpp').read_text().split('int main(){')[0]
guard=base.replace('bool step(I t','bool angular_guard();\nbool step(I t').replace('        if(ok)break;','        if(ok){if(!angular_guard())return false;break;}')
assert guard.count('if(!angular_guard())')==1
put('axial/guard.cpp',(guard+(root/'expansion_guard.cpp').read_text()).encode())
for f in 'action_constraints.py area_clock.py clock_phase.py clock_wavelength.py clock_epoch.py epoch_check.py clock_fold.py clock_graph.py action-constraints.txt clock-phase.txt clock-wavelength.txt clock-fold.txt'.split():
    put('cubic/'+f,(root/f).read_bytes())
for paper,ref,src in [
    ('cubic','190a13522684c3ae56db82bf087698e926ee631a','papers/cubic-boundary-response'),
    ('axial','7a283bbc921a310ec049198cfea70a91931e6537','papers/axial-constraint-transfer')]:
    archive=subprocess.check_output(['git','archive',ref,src+'/code',src+'/data'],cwd=repo)
    with tarfile.open(fileobj=io.BytesIO(archive)) as f:
        for item in f:
            if item.isfile():
                put(paper+'/packet/'+item.name.removeprefix(src+'/'),f.extractfile(item).read())
ref='e97a5ee4ccb70d3f9ec96777b2852219bd77484f'
for sub in ('code','data'):
    path='papers/cubic-boundary-response/'+sub
    assert subprocess.check_output(['git','rev-parse',ref+':'+path],cwd=repo)==subprocess.check_output(
        ['git','rev-parse','190a13522684c3ae56db82bf087698e926ee631a:'+path],cwd=repo)
for name in 'clock_graph.py clock_replay.py fourth_flow.py fourth_sources.py matched_curvature.py paper_check.py two-output.txt'.split():
    put('cubic/contrast/'+name,subprocess.check_output(
        ['git','show',ref+':research/stewards_validation/cubic-clock-persistence/'+name],cwd=repo))
put('review_histories.sh',(root/'review_histories.sh').read_bytes())
for name in 'volume_four.py tensor_five.py absolute_exit.py physical_exit.py absolute_sign.py exit_family.py absolute-exit.txt physical-exit.txt physical-cut.txt exit-budget.txt'.split():
    put('cubic/contrast/'+name,(root/name).read_bytes())
for name in 'quintic.py seventh.py sixth_modes.py exit_contrast.py exit-contrast.txt'.split():
    put('cubic/contrast/'+name,(root/name).read_bytes())
put('review_contrast.sh',(root/'review_contrast.sh').read_bytes())
put('review_baseline.sh',(root/'review_baseline.sh').read_bytes())
put('review_typeset.sh',(root/'review_typeset.sh').read_bytes())
put('review_replay.sh',(root/'review_replay.sh').read_bytes())
put('README.md',(root/'REVIEW-KIT.md').read_bytes())
put('SHA256SUMS',''.join(digest(p.read_bytes())+'  '+str(p.relative_to(out))+'\n' for p in sorted(out.rglob('*')) if p.is_file()).encode())
with zipfile.ZipFile(dest/'review-kit.zip','w') as z:
    for p in sorted(out.rglob('*')):
        if p.is_file():
            z.writestr(zipfile.ZipInfo(str(p.relative_to(dest)),(2026,12,12,0,0,0)),p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
