"""Bind the manuscript tables to the archived, independently reduced results."""

import json
import sys
from pathlib import Path

ROW_END = chr(92) * 2
PERCENT = chr(92) + '%'


def lo_hi(interval):
    return '['+', '.join(f'{v:+.4f}' for v in interval)+']'


note = Path(__file__).resolve().parent
lane = note.parent
mesh_path, mono_path = (map(Path,sys.argv[1:]) if len(sys.argv)==3 else
                        (lane/'kaiser-mesh-summary.json',lane/'kaiser-monopole-summary.json'))
mesh = json.loads(mesh_path.read_text())
mono = json.loads(mono_path.read_text())
narrow = {(row['target'],row['geometry']):row for row in mesh['narrow'] if row['mesh']==256}
assert len(narrow)==8
table=[]
for band in ('lower','upper'):
    for geometry,label in (('assignment-cell endpoint average','Assignment-cell endpoints'),
                           ('physical midpoint','Physical midpoint')):
        first=narrow[(band+' monopole',geometry)]
        full=narrow[(band+' full',geometry)]
        table.append(f"{band.title()} & {label} & {first['mean']:+.3f} & {full['mean']:+.3f} {ROW_END}")
narrow_header = '\\begin{center}\\small\\begin{tabular}{llrr}\\toprule'
narrow_columns = 'Input band & Output sight line & Input $P_0$ only & Full template ' + ROW_END + ' \\midrule'
narrow_footer = '\\bottomrule\\end{tabular}\\end{center}'
(note/'narrow-rows.tex').write_text(chr(10).join((narrow_header,narrow_columns,*table,narrow_footer))+chr(10))

selected=[r for r in mono['rows'] if r['mesh']==256 and r['input']=='through 0.080']
assert len(selected)==3
resolved=sum(lo>0 or hi<0 for lo,hi in (r['leakage']['interval'] for r in selected))
table=[]
for r in selected:
    table.append(f"{r['output_k']:.6f} & {r['monopole']['mean']:+.4f} & "
                 f"{r['leakage']['mean']:+.4f} {lo_hi(r['leakage']['interval'])} & "
                 f"{r['relative_leakage_percent']:+.2f}{PERCENT} {ROW_END}")
text=(
    rf"In the $256^3$ calculation through $0.080\,\unitk$, {'all three' if resolved==3 else f'{resolved} of three'} paired "
    rf"input-anisotropy contributions exclude zero at the simultaneous 95{PERCENT} integration "
    "threshold. The table gives the input monopole contribution, the added input "
    "$P_2+P_4$ contribution, and its signed ratio to the monopole-only value. The ratios "
    "summarize point estimates. The intervals apply to additive leakage."+'\n'
    r'\begin{center}\small\begin{tabular}{lrrr}\toprule'+'\n'
    r'Output $k$ & Input $P_0$ only & Added $P_2+P_4$ [interval] & Ratio \\ \midrule'
    +'\n'+'\n'.join(table)+'\n'+r'\bottomrule\end{tabular}\end{center}'+'\n'
    "All entries use the original fixed input mass and peak normalization. "
    "This calculation measures how the survey window couples input angular structure "
    "into the cross-monopole under these controlled conditions.\n")
(note/'monopole-text.tex').write_text(text)
