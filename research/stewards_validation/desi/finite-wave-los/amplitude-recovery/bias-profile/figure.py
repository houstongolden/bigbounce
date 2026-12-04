"""Render matched precision comparisons using only public numerical receipts."""
import csv,json
from pathlib import Path
from xml.etree import ElementTree as ET

p=Path(__file__).resolve().parent
old=json.loads((p.parent/'recovery.json').read_text())['report']
new=json.loads((p/'results.json').read_text())['reports']
rows=[]
for method in ['field','comparator']:
    v=new[method+'_joint']
    for i,target in enumerate([0,100,-100]):
        rows.append(dict(method=method,injected_contrast=target,fixed_bias_rmse=v['fixed_contrast_rmse'][i],
            free_bias_rmse=v['contrast_rmse'][i],change=v['rmse_delta'][i],
            change_ci_lo=v['rmse_delta_paired_ci'][i][0],change_ci_hi=v['rmse_delta_paired_ci'][i][1],
            fixed_transfer=old[method+'_joint']['transfer'],free_transfer=v['transfer'],
            free_boundary_count=v['any_boundary_count'][i]))
with (p/'paired-errors.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
root=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width='720',height='490',viewBox='0 0 720 490',
    role='img',attrib={'aria-labelledby':'title desc'})
ET.SubElement(root,'title',id='title').text='Free tracer biases increase the error on the recovered latitude contrast'
ET.SubElement(root,'desc',id='desc').text='Paired contrast RMSE increases for both estimators at all three injected contrasts. At +100 it rises from 22.44 to 28.90 for field-level mean removal and from 22.82 to 30.46 for the comparator.'
def node(tag,**a):return ET.SubElement(root,tag,{k:str(v) for k,v in a.items()})
def text(x,y,s,size=18,bold=False):
    node('text',x=x,y=y,fill='#172b3b',**{'font-family':'Arial, sans-serif','font-size':size,'font-weight':700 if bold else 400}).text=s
def line(x,y,xx,yy,color,width=1):node('line',x1=x,y1=y,x2=xx,y2=yy,stroke=color,**{'stroke-width':width})
def pair(x,y,isfree):
    if isfree:node('rect',x=x-6,y=y-6,width=12,height=12,fill='#a34216')
    else:node('circle',cx=x,cy=y,r=6,fill='#126282')
node('rect',width=720,height=490,fill='white')
text(28,42,'Free tracer biases increase the contrast error',28,True)
text(28,74,'Joint monopole and quadrupole fits on 96 paired synthetic fields',18)
pair(42,108,False);text(56,114,'Fixed bias');pair(220,108,True);text(236,114,'Separate free bias at each latitude')
xx=lambda v:225+(v-15)*420/20
for tick in (15,20,25,30,35):
    x=xx(tick);line(x,146,x,395,'#d9dfe2');text(x-10,425,str(tick),16)
for i,row in enumerate(rows):
    y=[183,217,251,310,344,378][i]
    if i in (0,3):text(28,y-18,['Field-level mean removal','Power comparator'][i//3],17,True)
    text(60,y+6,'fNL contrast '+format(row['injected_contrast'],'+d'),16)
    x0,x1=xx(row['fixed_bias_rmse']),xx(row['free_bias_rmse'])
    line(x0,y,x1,y,'#8698aa',2);pair(x0,y,False);pair(x1,y,True)
text(178,460,'Contrast root-mean-square error (fNL units)',19,True)
ET.indent(root);ET.ElementTree(root).write(p/'bias-recovery.svg',encoding='utf-8',xml_declaration=True)
