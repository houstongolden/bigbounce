"""Render the first-shell latitude comparison directly from the saved receipt."""
import csv
import json
from pathlib import Path
from xml.etree import ElementTree as ET

p=Path(__file__).resolve().parent
r=json.loads((p/'results.json').read_text())
groups=[('fixed_x','Equatorial x'),('fixed_isotropic','All directions'),('band_x','Equatorial x'),('band_isotropic','All directions')]
rows=[]
for key,_ in groups:
    for region in ('low','high'):
        v=r['scenarios'][region][key]
        rows.append(dict(scenario=key,latitude=region,exact=v[0][1][0],comparator=v[1][1][0],
                         difference=v[1][1][0]-v[0][1][0]))
with (p/'first-shell.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',viewBox='0 0 750 530',width='750',height='530',
               role='img',attrib={'aria-labelledby':'title desc'})
ET.SubElement(svg,'title',id='title').text='Direction dependence of the quadrupole discrepancy in two latitude cuts'
av=[v for v in rows if v['scenario']=='band_isotropic']
ET.SubElement(svg,'desc',id='desc').text=('Dots show low latitude and squares high latitude. '
    +'For isotropic finite-band input, comparator minus field-level response is '
    +f"{av[0]['difference']:+.8f} at low latitude and {av[1]['difference']:+.8f} at high latitude.")
def add(tag,**attrs):
    return ET.SubElement(svg,tag,{k:str(v) for k,v in attrs.items()})
def text(x,y,s,size=18,bold=False):
    add('text',x=x,y=y,fill='#162936',**{'font-family':'Arial, sans-serif','font-size':size,'font-weight':700 if bold else 400}).text=s
def line(x,y,xx,yy,c,w=1):
    add('line',x1=x,y1=y,x2=xx,y2=yy,stroke=c,**{'stroke-width':w})
def mark(x,y,high):
    if high:add('rect',x=x-5,y=y-5,width=10,height=10,fill='#a54013')
    else:add('circle',cx=x,cy=y,r=5.5,fill='#07567b')
add('rect',width=750,height=530,fill='#ffffff')
text(30,42,'How direction changes the quadrupole discrepancy',26,True)
text(30,73,'First output shell  ·  0.002 ≤ k < 0.004 h/Mpc  ·  northern mock1 randoms',17)
mark(41,109,False);text(56,115,'Low |b| ≤ 40°')
mark(260,109,True);text(276,115,'High |b| > 40°')
# Round axis endpoints outwards to the nearest integer in displayed units.
import math
xs=[v['difference']*1000 for v in rows]
left,right=min(-1,math.floor(min(xs))),max(1,math.ceil(max(xs)))
def xx(value):return 245+(value-left)*445/(right-left)
for t in range(left,right+1):
    if t==0 or right-left<10 or t%2==0:
        line(xx(t),160,xx(t),432,'#61727e' if t==0 else '#e3e7e9',1.5 if t==0 else 1)
        text(xx(t)-8,457,str(t),15)
text(30,163,'Single q = 0.001 h/Mpc',18,True)
text(30,313,'Band 0.0008–0.0012 h/Mpc',18,True)
for i,(key,label) in enumerate(groups):
    y=[208,265,358,415][i]
    text(30,y+5,label,17)
    v0,v1=rows[2*i:2*i+2]
    x0,x1=[xx(v['difference']*1000) for v in (v0,v1)]
    line(x0,y-6,x1,y+6,'#a5acb4',2)
    mark(x0,y-6,False);mark(x1,y+6,True)
text(85,494,'Comparator minus field-level response (units of 10⁻³)',20,True)
text(118,520,'Positive values mean the comparator gives a larger signed response.',15)
ET.indent(svg);ET.ElementTree(svg).write(p/'latitude-response.svg',encoding='utf-8',xml_declaration=True)
