"""Six single-observation conflicts share just three accurate records on Narrow."""
import argparse
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from .plot_ring_flight import LINE
from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_order import RUST
from .plot_ring_remainder import read


def plot(folder: Path, destination: Path):
    scenarios = {r['scenario']:r for r in read(folder, 'scenarios')}
    conflicts = [r for r in read(folder,'conflicts') if r['case']=='narrow' and r['width_mm']=='0.0'
                 and r['reference']=='none' and r['readout']=='full']
    grids = {r['grid']:r for r in read(folder,'grids')}
    rows = {int(r['geometry']):(r,scenarios[r['scenarios'].split()[0]]) for r in conflicts}
    selected = (1425,481,1577)
    if len(conflicts)!=6 or len({r['accurate'] for r in conflicts})!=3 or any(
            len({rows[n][0][key] for n in selected})!=3 for key in ('alert','accurate')):
        raise ValueError('expected three disjoint conflicts')
    fig = plt.figure(figsize=(14.7,8.1))

    def text(x,y,s,size=12,color=INK,bold=False,ha='center'):
        fig.text(x,y,s,ha=ha,va='center',size=size,color=color,weight='bold' if bold else 'normal')

    def line(x,y,u,v,color=LINE,lw=1,ls='-',z=1):
        fig.add_artist(Line2D([x,u],[y,v],transform=fig.transFigure,color=color,ls=ls,lw=lw,zorder=z))

    def dot(x,y,color):
        fig.add_artist(Line2D([x],[y],transform=fig.transFigure,marker='o',ms=10,mfc=color,
                              mec='white',mew=1.4,zorder=5))

    text(.04,.934,'Six conflicts can involve just three accurate records',21,bold=True,ha='left')
    text(.04,.868,'Narrow point map   ·   Each link joins two explanations for the same four signed movements. '
         'One grid is fixed within each explanation.',12,MUTED,ha='left')
    line(.04,.817,.96,.817)
    line(.49,.14,.49,.79)
    text(.122,.753,'Incompatible pair',12.7,RUST,True)
    text(.393,.753,'Accurate pair',12.7,TEAL,True)
    right = {'1223':.573, '1213':.34, '1221':.251}
    ends = {}
    for k,y in zip((22,177,1425,1893,481,1577),(.686,.609,.532,.455,.34,.251),strict=True):
        row,r = rows[k]
        n=row['accurate']
        p,q=sorted(map(int,(r['start_b'],r['end_b'])))
        ends[n]=f'{p} ↔ {q}'
        chosen=k in selected
        text(.159,y,f"{r['start_a']} → {r['end_a']}",12.3,RUST,chosen,'right')
        line(.18,y,.344,right[n],INK if chosen else '#9eafba',3.2 if chosen else 1.8,
             '-' if chosen else (0,(3,2)))
        dot(.18,y,RUST)
    for n,y in right.items():
        dot(.344,y,TEAL)
        text(.368,y,ends[n],12.5,TEAL,True,'left')
    text(.261,.164,'The three solid links share no records.',11.9,bold=True)

    row,r=rows[1425]
    if not row['circulation_link'] or r['steps_a']!=r['steps_b'] or r['steps_a']!='0 2 0 -1':
        raise ValueError('example changed')
    text(.528,.754,'One conflict survives the circulation check',14.1,bold=True,ha='left')
    text(.528,.687,'Image marks are 0.8 µm apart. Both horizontal counts are zero.',11.2,MUTED,ha='left')
    for x,k,color in [(.777,'a',RUST),(.904,'b',TEAL)]:
        text(x,.606,f"{r['start_'+k]} → {r['end_'+k]}",13.3,color,True)
    line(.528,.567,.956,.567)
    a,b = (grids[r['grid_'+side]] for side in 'ab')
    for y,label,values in [
            (.52,'Vertical offset',[f"{float(F(t['z_phase'])):g} µm" for t in (a,b)]),
            (.445,'Facing move',['Up 2 steps','Up 2 steps']),
            (.37,'Far move',['Down 1 step','Down 1 step']),
            (.272,'Upper reference',[f"{t['z_plus']} {'step' if t['z_plus']=='1' else 'steps'}" for t in (a,b)])]:
        text(.528,y,label,11.9,MUTED,ha='left')
        for x,v in zip((.777,.904),values,strict=True):
            text(x,y,v,12,bold=y==.272)
    line(.528,.321,.956,.321)
    text(.528,.166,'The upper reference gap distinguishes these explanations.',11.7,INK,True,'left')
    line(.04,.103,.96,.103)
    text(.04,.05,'The same accurate record can be read in either direction. '
         'Each comparison uses one order for every signed change. Offsets stay fixed during a redraw.',
         11.3,MUTED,ha='left')
    fig.savefig(destination,dpi=128,facecolor='white')
    plt.close(fig)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('destination',type=Path)
    args=parser.parse_args()
    plot(args.folder,args.destination)
