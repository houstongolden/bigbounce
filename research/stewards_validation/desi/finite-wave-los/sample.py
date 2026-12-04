"""Fetch bounded public FITS ranges only. Store lossless float columns and block indices."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib
import io
import json
import sys

import numpy as np
from astropy.io import fits

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'pooled-selection'))
from measure import get

NAME='QSO_ffa_NGC_0_clustering.ran.fits'
URL='https://data.desi.lbl.gov/public/dr1/survey/catalogs/dr1/mocks/EZmock/dark/v1/mock1/'+NAME


def main():
    header,receipt=get(URL,0,28800)
    stream=io.BytesIO(header)
    assert fits.Header.fromfile(stream)['NAXIS']==0
    h=fits.Header.fromfile(stream)
    assert h['XTENSION']=='BINTABLE' and h['PCOUNT']==0
    offset,stride,n=stream.tell(),h['NAXIS1'],h['NAXIS2']
    def block(i):
        row=(2*i+1)*n//48-64
        data,record=get(URL,offset+row*stride,128*stride)
        sub=h.copy();sub['NAXIS2']=128
        table=fits.BinTableHDU.fromstring(sub.tostring().encode('ascii')+data).data
        fields=[table[k] for k in ('RA','DEC','Z','WEIGHT','WEIGHT_FKP')]
        return np.column_stack([*fields,np.full(128,i)]),dict(**record,first_row=row)
    with ThreadPoolExecutor(4) as pool:
        rows,blocks=zip(*pool.map(block,range(24)))
    path=HERE/'random-strata.npy'
    np.save(path,np.vstack(rows),allow_pickle=False)
    ref=next(line.split()[0] for line in (HERE.parent/'pilot/SHA256SUMS').read_text().splitlines() if line.split()[1]==NAME)
    meta=dict(url=URL,archived_full_sha256=ref,header=receipt,blocks=blocks,table_rows=n,
              row_bytes=stride,columns=['RA','DEC','Z','WEIGHT','WEIGHT_FKP','block'],
              bytes_fetched=28800+24*128*stride,sample_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    (HERE/'provenance.json').write_text(json.dumps(meta,indent=2)+'\n')


if __name__=='__main__':
    main()
