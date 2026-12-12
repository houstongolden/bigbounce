"""Audit the exact review PDFs, not an installed manuscript working tree."""
from hashlib import sha256
from pathlib import Path
import json
import re
import subprocess
import tarfile

root = Path(__file__).resolve().parent
manifest = json.loads((root/'review-sources.json').read_text())
repo = 'https://github.com/houstongolden/bigbounce'
refs = {}
evidence = set()
def fetch(url):
    return subprocess.check_output(['curl','-fsSL','--max-time','30','--retry','2',url])

def clean(s):
    return re.sub('[^a-z0-9]','',s.lower().replace('γ','gamma'))

for name in ['axial','cubic']:
    pdf = root/(name+'-review.pdf')
    archive = root/(name+'-review-source.tar.gz')
    for file,key in [(pdf,'pdf_sha256'),(archive,'source_sha256')]:
        assert sha256(file.read_bytes()).hexdigest()==manifest[name][key]
    with tarfile.open(archive) as src:
        tex,bib,bbl = [src.extractfile(f).read().decode() for f in ['main.tex','references.bib','main.bbl']]
    links = set(re.findall(r'https://\S+',subprocess.check_output(['pdfinfo','-url',pdf],text=True)))
    expected = set(re.findall(r'https://[^}\s]+',tex))
    cited = {k for group in re.findall(r'\\cite\{([^}]+)\}',tex) for k in group.split(',')}
    assert cited==set(manifest[name]['citation_keys'])
    for entry in bib.split('@article{')[1:]:
        k = entry.split(',')[0]
        assert k in cited and '{'+k+'}' in bbl
        fields = dict(re.findall(r'^\s*(\w+)=\{(.*)\},',entry,re.M))
        expected.update([fields['url'],'https://doi.org/'+fields['doi']])
        assert fields['url']=='https://arxiv.org/abs/'+fields['eprint']
        if k in refs:
            assert fields==refs[k]
        refs[k] = fields
    assert links==expected,(links-expected,expected-links)
    evidence.update(x for x in links if x.startswith(repo+'/'))
    print(name,len(cited),'bibliography entries,',len(links),'unique PDF targets',flush=True)

for k,f in sorted(refs.items()):
    message = json.loads(fetch('https://api.crossref.org/works/'+f['doi']))['message']
    assert clean(message['title'][0])==clean(f['title']),(message['title'],f['title'])
    assert [a['family'] for a in message['author']]==[x.split()[-1] for x in f['author'].split(' and ')]
    assert str(message['published']['date-parts'][0][0])==f['year']
    print(f['eprint'],f['doi'],message['title'][0],flush=True)

for url in sorted(evidence):
    kind,rev,path = url[len(repo)+1:].split('/',2)
    assert re.fullmatch('[0-9a-f]{40}',rev)
    if kind=='tree':
        path += '/'+('MPFR.md' if path.endswith('axial-expansion-bracket') else
                     'OBLIQUE-STABILITY.md' if path.endswith('bianchi-dhost-axial') else 'README.md')
    else:
        assert kind=='blob'
    local = subprocess.check_output(['git','show',rev+':'+path],cwd=root)
    assert fetch('https://raw.githubusercontent.com/houstongolden/bigbounce/'+rev+'/'+path)==local
    print(kind,rev,path,sha256(local).hexdigest(),flush=True)
