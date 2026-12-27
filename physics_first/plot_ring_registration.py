"""R404. One registration example and the cost of sharing reference shifts."""
import argparse
from math import isclose
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from .plot_ring_flight import BLUE, LINE
from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_movements import length
from .plot_ring_order import RUST
from .plot_ring_remainder import read


def inputs(folder):
    row, = [r for r in read(folder,'contacts') if r['problem']=='pairs'
            and r['measurement']=='combined' and r['case']=='narrow' and r['width_mm']=='0.0']
    if (row['alert'],row['accurate'],row['order'],row['weight']) != ('1476','1223','same','4'):
        raise ValueError('expected the Narrow example')
    g = length(row,'g')
    if not (isclose(length(row,'residual'),4*g) and isclose(length(row,'h'),1/3)):
        raise ValueError('unexpected registration bound')
    levels = [r for r in read(folder,'aggregate') if r['problem']=='pairs'
              and r['measurement']=='position' and r['scope']=='first']
    if not all(int(r['maps'])==10 and length(r,'h')==.25 for r in levels):
        raise ValueError('expected the ten first movement maps')
    return row, levels


def example(fig, text, row):
    g = length(row,'g')
    text(.044,.715,'Moving both positions together closes both gaps.',12.0,MUTED)
    for x,color,label in [(.044,RUST,'17 → 21  ·  Incompatible'),(.265,BLUE,'0 → 23  ·  Both accurate')]:
        text(x,.660,label,11.9,color,True)
    for y,side,title in [(.511,'facing','Facing'),(.302,'far','Far')]:
        mid = length(row,side)
        ax = fig.add_axes([.187,y-.066,.165,.132])
        ax.set(xlim=(0,g),ylim=(mid-2*g,mid+2*g))
        ax.axis('off')
        text(.044,y,title,13,INK,True)
        for sign,color in [(1,RUST),(-1,BLUE)]:
            start = mid+sign*2*g
            text(.171,y+sign*.066,f'{start:+.3f}',12.7,color,True,'right')
            ax.plot([0,g],[start,mid],color=color,lw=2.7,clip_on=False)
            ax.scatter([0],[start],s=68,color=color,clip_on=False,zorder=3)
        ax.scatter([g],[mid],s=120,color=TEAL,edgecolor='white',lw=1.6,zorder=4,clip_on=False)
        text(.363,y,f'{mid:+.3f} µm',13.1,TEAL,True)
    for x,lab in [(.187,'0'),(.352,f'{g:.4f}')]:
        text(x,.197,lab,11.6,MUTED,False,'center')
    text(.268,.152,'Reference shift per tracing (µm)',12,INK,False,'center')


def counts(fig, text, rows):
    xs = [length(r,'g') for r in rows]
    one, all_at_once, disjoint = [[int(r[k]) for r in rows] for k in
                                  ('individual','joint_links','joint_disjoint')]
    if xs[0]!=0 or xs!=sorted(set(xs)) or len(set(disjoint))!=1 or one[-1]!=all_at_once[-1]:
        raise ValueError('different shift steps')
    text(.532,.715,'Each tracing keeps its shift on every use of that map.',12.0,MUTED)
    ax = fig.add_axes([.573,.23,.371,.342])
    ax.set(xlim=(0,xs[-1]*1.10),ylim=(7,32),xticks=xs,
           xticklabels=[f'{x:.3f}' if x else '0' for x in xs],yticks=sorted(set(one+all_at_once)))
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0,pad=8,labelsize=11.6,colors=MUTED)
    ax.grid(axis='x',lw=.9,color=LINE,ls='--')
    ax.grid(axis='y',lw=1,color=LINE)
    edge = xs[-1]*1.10
    ax.fill_between(xs+[edge], one+[one[-1]], all_at_once+[all_at_once[-1]],
                    color='#e9f3f7',step='post',zorder=0)
    ax.set_ylabel('Number of matches',color=INK,labelpad=9,fontsize=12)
    ax.set_xlabel('Allowed reference shift per tracing (µm)',labelpad=10,color=INK,fontsize=12)
    for color,values,x,label,style in [(BLUE,one,.536,'One at a time','--'),
                                       (TEAL,all_at_once,.683,'Together','-')]:
        fig.add_artist(Line2D([x,x+.029],[.66,.66],color=color,lw=2.7,ls=style,
                              transform=fig.transFigure))
        text(x+.037,.66,label,11.8,color,True)
        y = None
        for i,(start,value) in enumerate(zip(xs,values,strict=True)):
            end = xs[i+1] if i+1<len(xs) else ax.get_xlim()[1]
            ax.plot([start,end],[value,value],color=color,lw=2.8,ls=style,zorder=3)
            if y is not None and y!=value:
                ax.plot([start,start],[y,value],color=color,ls=':',lw=1.5,zorder=3)
                ax.scatter([start],[y],s=64,color='white',edgecolor=color,lw=1.9,zorder=4)
            if value!=y:
                ax.scatter([start],[value],s=88,color=color,edgecolor='white',lw=1.3,
                           zorder=5,clip_on=False)
            y = value
    for i in range(1, len(xs)):
        if one[i-1]!=one[i] and all_at_once[i-1]==all_at_once[i]==one[i-1]:
            ax.scatter([xs[i]],[all_at_once[i]],s=20,color=TEAL,zorder=6)
    mid = (xs[-2]+xs[-1])/2
    ax.text(mid,(one[-2]+all_at_once[-2])/2,f'Shared shifts limit\nthe total to {all_at_once[-2]}',
            ha='center',va='center',
            color=INK,fontsize=11.7,linespacing=1.38)
    text(.532,.104,f'Without reusing a record, the maximum stays at {disjoint[0]}.',11.9,TEAL,True)


def plot(folder: Path, destination: Path):
    row,levels = inputs(folder)
    fig = plt.figure(figsize=(15.2,8.5))
    def text(x,y,label,size=12,color=INK,bold=False,align='left'):
        fig.text(x,y,label,va='center',ha=align,color=color,size=size,
                 weight='bold' if bold else 'normal')
    for x,y,u,v in [(.04,.832,.96,.832),(.496,.092,.496,.79),(.04,.075,.96,.075)]:
        fig.add_artist(Line2D([x,u],[y,v],transform=fig.transFigure,lw=1,color=LINE))
    text(.04,.943,'A shift of the reference can hide both differences',23,INK,True)
    text(.04,.881,'Compare drawings of a single modeled release at 9 mm. Each panel fixes the spacing allowance h at its earlier first match.',13,MUTED)
    text(.044,.774,'Narrow   ·   With signed circulation, h = ⅓ µm',14.6,INK,True)
    text(.532,.774,'Ten maps   ·   Movements alone, h = ¼ µm',14.6,INK,True)
    example(fig,text,row)
    counts(fig,text,levels)
    spacing = length(row,'facing')-length(row,'far')
    text(.044,.104,f'The spacing change stays at {spacing:+.3f} µm for both pairs.',11.9,TEAL,True)
    text(.04,.036,'Shifts act along flight. The velocities, outlines and estimates of slowing stay fixed. Counts apply only to the selected records.',11.4,MUTED)
    fig.savefig(destination,dpi=128,facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('destination',type=Path)
    args = parser.parse_args()
    plot(args.folder,args.destination)
