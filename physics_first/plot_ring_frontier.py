"""R405. Read the first match from the lower of the Wide and Narrow curves."""
import argparse
from math import isclose
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from .plot_ring_flight import LINE
from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_movements import length
from .plot_ring_order import RUST
from .plot_ring_remainder import read


def inputs(folder):
    def paired(rows):
        return [r for r in rows if r['problem']=='pairs' and r['measurement']=='combined']

    records = paired(read(folder,'pieces'))
    curves = {}
    for name in ('wide','narrow','all'):
        points = [r for r in records if r['case']==name and r['width_mm'] in ('0.0','')
                  and r['given']=='g' and r['kind']=='point']
        curves[name] = [(length(r,'lo'), length(r,'left')/2) for r in points]
    half = paired(read(folder,'half'))
    examples = []
    for name in ('wide','narrow'):
        matches = [r for r in half if r['scope']==name]
        if len(matches)!=3 or len({(r['geometry'],r['h_um']) for r in matches})!=1:
            raise ValueError('expected one example at all three widths')
        r = matches[0]
        i,j,k,l = (r[t] for t in ('first_a','second_a','first_b','second_b'))
        if r['order']=='both':
            k,l = l,k
        examples.append((length(r,'g'), length(r,'coordinate'), f'{i} → {j}   and   {k} → {l}'))
    if {r['case'] for r in half if r['scope']=='all'} != {'wide'}:
        raise ValueError('unexpected first match')
    return curves, examples


def plot(folder: Path, destination: Path):
    curves, examples = inputs(folder)
    (g,w,wide),(g2,n,narrow) = examples
    (zero,high),(start,top),(stop,low) = curves['narrow']
    (_,left),(cross,level),(end,last) = curves['all']
    if not (zero == 0 and high == top and stop == end and low == last and
            curves['wide']==[(0,w)] and w == left == level and
            start < g == g2 < cross < end and isclose(g*2,end) and
            isclose(top-2*(g-start),n) and isclose(top-2*(cross-start),level)):
        raise ValueError('unexpected frontier data')
    fig = plt.figure(figsize=(15,8.2))
    def text(x,y,label,size=12,color=INK,bold=False,align='left'):
        fig.text(x,y,label,va='center',ha=align,fontsize=size,color=color,
                 weight='bold' if bold else 'normal')

    def rule(x,y,u,v):
        fig.add_artist(Line2D([x,u],[y,v],transform=fig.transFigure,lw=1,color=LINE))

    text(.042,.937,'Halving the reference shift puts Wide first',24,INK,True)
    text(.042,.875,'Two pairs of tracings must agree in both outline movements and both signed changes in circulation.',13.4,MUTED)
    rule(.04,.827,.96,.827)
    rule(.672,.126,.672,.784)
    rule(.04,.095,.96,.095)
    text(.043,.77,'First matches on Wide and Narrow',15.3,INK,True)
    text(.043,.72,'The solid line marks the first match across all ten maps.',12.4,MUTED)

    ax = fig.add_axes([.109,.232,.529,.422])
    edge = .155
    ax.set(xlim=(0,edge),ylim=(.142,.332),
           xticks=[0,.03,g,cross,stop],
           xticklabels=['0','0.03',f'{g:.4f}',f'{cross:.4f}',f'{stop:.4f}'],
           yticks=[low,.20,.25,.30],yticklabels=['⅙','0.20','0.25','0.30'])
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0,pad=10,labelsize=11.7,colors=MUTED)
    ax.grid(axis='y',lw=.9,color=LINE)
    ax.set_xlabel('Allowed reference shift per tracing, g (µm)',color=INK,labelpad=12,fontsize=12.2)
    ax.set_ylabel('Error allowed per saved coordinate (µm)',color=INK,labelpad=12,fontsize=12.1)
    ax.axvline(g,color=INK,lw=1.25,ls=(0,(3,3)))
    ax.vlines([cross,stop],ax.get_ylim()[0],[level,low],colors=MUTED,lw=1.1,linestyles=':')
    ax.plot([0,cross],[w,w],lw=3.6,color=RUST,solid_capstyle='round',zorder=3)
    ax.plot([cross,edge],[w,w],lw=2.2,color=RUST,ls=(0,(5,3)))
    ax.plot([0,start,cross],[high,high,level],lw=2.2,color=TEAL,ls=(0,(5,3)))
    ax.plot([cross,stop,edge],[level,low,low],lw=3.6,color=TEAL,solid_capstyle='round',zorder=3)
    ax.scatter([g,g,cross,stop],[w,n,level,low],s=[111,96,85,76],color=[RUST,TEAL,INK,TEAL],
               edgecolors='white',linewidth=1.45,zorder=4)
    for x,y,label,color,align in [(.003,high+.011,'Narrow',TEAL,'left'),
                                  (.003,w+.012,'Wide first',RUST,'left'),
                                  (.106,w+.013,'Both tie',INK,'left'),
                                  (.123,low+.012,'Narrow first',TEAL,'right'),
                                  (g-.003,.18,'Half shift',INK,'right')]:
        ax.text(x,y,label,color=color,ha=align,va='center',fontsize=12,weight='bold')
    ax.plot([cross+.002,.104],[level+.003,w+.013],lw=1,color=INK)
    for tick in ax.get_xticklabels()[2:3]:
        tick.set_color(INK)
        tick.set_weight('bold')

    text(.704,.77,f'At half shift, g ≈ {g:.4f} µm',15.3,INK,True)
    text(.704,.719,'Each result holds at three widths.',12.1,MUTED)
    for y,name,color,v,ids in [(.62,'Wide',RUST,w,wide),(.455,'Narrow',TEAL,n,narrow)]:
        text(.704,y,name,14.2,color,True)
        text(.954,y,f'{v:.4f} µm',16,color,True,'right')
        text(.704,y-.062,ids,13.2)
    rule(.704,.325,.952,.325)
    text(.704,.267,'Wide needs no reference shift.',12.4,INK,True)
    text(.704,.207,'Beyond the tie, Narrow can',12.2,MUTED)
    text(.704,.163,'match with smaller coordinate errors.',12.2,MUTED)
    text(.042,.048,'One modeled release at 9 mm. Lower first matches at 0.4330 µm per coordinate. Neither Upper map permits a circulation match.',
         11.5,MUTED)
    fig.savefig(destination,dpi=128,facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('destination',type=Path)
    args = parser.parse_args()
    plot(args.folder,args.destination)
