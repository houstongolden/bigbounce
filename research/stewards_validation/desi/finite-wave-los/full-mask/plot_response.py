"""Regenerate the source-checked SVG and long-form CSV with Python 3."""
import csv
import hashlib
import json
import math
from pathlib import Path
from xml.etree import ElementTree as ET

here = Path(__file__).resolve().parent
pin = '79d4de734f9634ea18a90a86b9a9ec23c2f9c583'
digest = '3f58f2f912e8cac70f82cfe144409f4dbcddccea41204721428da4adb3bd4bd7'
raw = (here / 'results.json').read_bytes()
assert hashlib.sha256(raw).hexdigest() == digest
meshes = json.loads(raw)['meshes']
assert [(m['nmesh'], m['shift_cell']) for m in meshes] == [(48,0),(48,.5),(96,0),(96,.5)]
edges = json.loads((here.parents[1] / 'fit-dev/fft-full.json').read_text())['edges']
assert len(edges) == 10 and all(math.isclose(x, .002*(i+1)) for i,x in enumerate(edges))
rows = []
for pole in ('P0','P2'):
    for j in range(9):
        data = [m['poles'][pole] for m in meshes]
        delta = [d['rank_one'][j] - d['exact'][j] for d in data]
        spread = max(abs(v-delta[2]) for v in delta)
        for i,m in enumerate(meshes):
            rows.append(dict(pole=pole, shell=j+1, k_lo_h_Mpc=edges[j], k_hi_h_Mpc=edges[j+1],
                nmodes=m['nmodes'][j], nmesh=m['nmesh'], shift_cells=m['shift_cell'],
                exact=data[i]['exact'][j], comparator=data[i]['rank_one'][j], difference=delta[i],
                reference_difference=delta[2], max_abs_grid_shift=spread,
                max_relative_grid_shift=spread/abs(delta[2]), receipt_commit=pin, receipt_sha256=digest))
with (here/'response.csv').open('w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)

svg = ET.Element('svg', xmlns='http://www.w3.org/2000/svg', viewBox='0 0 760 700',
                 role='img', attrib={'aria-labelledby':'title desc'})
ET.SubElement(svg,'title',id='title').text='Full mock1 mask resolves the first-shell quadrupole discrepancy'
ET.SubElement(svg,'desc',id='desc').text=('First shell, unshifted 96 cubed mesh: quadrupole field response minus 0.00096132, '
    'comparator minus 0.00301908. All four grid discrepancies are negative. Across grids, the sign changes '
    'in monopole shells 8 and 9 and quadrupole shells 4 and 9. Bars show numerical sensitivity, not uncertainty.')
def element(tag, **attrs):
    return ET.SubElement(svg, tag, {k:str(v) for k,v in attrs.items()})
def label(x,y,value,size=16,color='#172d42',bold=False):
    element('text',x=x,y=y,fill=color,**{'font-family':'Arial, sans-serif','font-size':size,
            'font-weight':700 if bold else 400}).text=value
def line(x,y,xx,yy,color,width=1):
    element('line',x1=x,y1=y,x2=xx,y2=yy,stroke=color,**{'stroke-width':width})
element('rect',width=760,height=700,fill='white')
label(40,46,'Mean removal in the DESI mock1 footprint',30,bold=True)
label(40,76,'NGC, |b| ≤ 40°   ·   one incident plane wave, q = 0.001 h/Mpc',18)
label(40,127,'First shell  ·  0.002 ≤ k < 0.004 h/Mpc',22,bold=True)
label(40,162,'Response',17,bold=True)
label(205,162,'Field-level',17,bold=True)
label(378,162,'Comparator',17,bold=True)
label(560,162,'Grid spread¹',17,bold=True)
for i,r in enumerate(r for r in rows if r['shell']==1 and r['nmesh']==96 and r['shift_cells']==0):
    y = 194 + 30*i
    for x,s in [(40,r['pole']),(205,f"{r['exact']:+.8f}"),(378,f"{r['comparator']:+.8f}"),
                (560,f"{100*r['max_relative_grid_shift']:.2f}%")]:
        label(x,y,s,18)
label(40,280,'Comparator minus field-level response',22,bold=True)
label(40,308,'Signed difference divided by |96³ unshifted difference| in each shell.',17)
label(40,334,'Dot = 96³ unshifted. Whisker = full range across four grids.',17)
colors=['#165785','#ad4c18']
for i,pole in enumerate(('P0','P2')):
    center=422+i*134
    label(40,center-45,pole,18,colors[i],True)
    def y(v): return center-v*16
    for t in (-2,0,2):
        label(80,y(t)+5,str(t),14)
        line(108,y(t),710,y(t),'#84939a' if t==0 else '#e2e7e9')
    for j in range(9):
        group=[r for r in rows if r['pole']==pole and r['shell']==j+1]
        v=[r['difference']/abs(r['reference_difference']) for r in group]
        x=135+68*j
        low,high=y(min(v)),y(max(v))
        line(x,low,x,high,colors[i],2)
        for yy in (low,high): line(x-5,yy,x+5,yy,colors[i],2)
        element('circle',cx=x,cy=y(v[2]),r=4,fill=colors[i])
        if i: label(x-5,616,str(j+1),16)
label(310,644,'Fourier shell index',16)
label(40,678,'¹ Maximum shift in the signed difference relative to the 96³ reference.',15)
ET.indent(svg)
ET.ElementTree(svg).write(here/'response.svg',encoding='utf-8',xml_declaration=True)
