"""Read only the two existing development selections and hash-checked mock1 tracer."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from cross_variance import DESI,WAVE,assign,tracer_moments

def prepare(tracer_path=None):
    record=json.loads((DESI/'pilot/results.json').read_text())['files']['QSO_ffa_NGC_clustering.dat.fits']
    if tracer_path is not None:
        record={**record,'url':Path(tracer_path).resolve().as_uri()}
    blocks={'low':[],'high':[]}
    def collect(key,indices,xyz,wt):
        blocks[key].append(np.column_stack((xyz,wt)))
    tracer_moments(record,collect)
    return {k:np.concatenate(v) for k,v in blocks.items()}

def support_row(region):
    rows=json.loads((HERE.parents[2]/'input.json').read_text())['inputs']
    row=next(r for r in rows if r['latitude']==region)
    path=WAVE/('angular-response' if region=='low' else 'radial-latitude')/'selected.f64'
    with path.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
    return np.memmap(path,dtype='<f8',mode='r').reshape(-1,4)[7::16]
