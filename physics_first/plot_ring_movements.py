"""R403. Show where equal spacing and equal movements occur in one plane."""
import argparse
from math import isclose, sqrt
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from .plot_ring_flight import BLUE, LINE
from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_order import RUST
from .plot_ring_remainder import read


def length(row, name):
    exact = (int(row[name+'_x']) + sqrt(3)*int(row[name+'_z']))/int(row[name+'_den'])
    if not isclose(exact, float(row[name+'_um']), abs_tol=5.01e-10, rel_tol=0):
        raise ValueError('unexpected display value')
    return exact


def inputs(folder):
    def pairs(name):
        return [r for r in read(folder, name)
                if r['problem']=='pairs' and r['measurement']=='combined']

    old, = [r for r in pairs('prior') if r['case']=='narrow' and r['width_mm']=='0.0']
    if (old['alert'],old['accurate'],old['order']) != ('1476','1223','same'):
        raise ValueError('unexpected previous first contact')
    series = {}
    for name,n in [('wide',3),('narrow',3),('lower',2),('upper',2)]:
        rows = [r for r in pairs('summary') if r['case']==name]
        if len(rows)!=n:
            raise ValueError('map count')
        if name=='upper':
            if any(r['h_um'] or r['prior_um'] or int(r['eligible']) for r in rows):
                raise ValueError('new signed circulation match')
        else:
            series[name], = {(length(r,'prior'),length(r,'h')) for r in rows}
    first, = pairs('totals')
    if length(first,'h')!=series['wide'][1] or first['first_maps']!='3':
        raise ValueError('different first maps')
    return old, series


def example(fig, row):
    h = length(row,'prior')
    centers = [(int(row[k+'_x'])+sqrt(3)*int(row[k+'_z']))/2 for k in ('facing','far')]
    dx,dy = [int(row[k+'_weight'])*h/2 for k in ('facing','far')]
    x,y = centers
    lo, hi = x-dx, y+dy
    if not (isclose(lo,hi) and lo>0 and isclose(length(row,'fixed_order'),x*h/dx)):
        raise ValueError('diagonal must touch above zero')
    ax = fig.add_axes([.089,.225,.365,.478])
    ax.set(xlim=(-.36,1.46), ylim=(-.94,.90), aspect='equal',
           xticks=[0,.5,1], yticks=[-.5,0,.5])
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, labelsize=11, colors=MUTED)
    ax.axvline(0,color=LINE,lw=1.4)
    ax.axhline(0,color=LINE,lw=1.4)
    ax.plot([-.36,.9],[-.36,.9],ls=(0,(4,3)),color=RUST,lw=2)
    ax.add_patch(Rectangle((lo,y-dy),2*dx,2*dy,facecolor='#e1f1f5',
                           edgecolor=BLUE,lw=1.8,zorder=3))
    ax.scatter([lo],[hi],s=95,c=RUST,edgecolors='white',lw=1.1,zorder=4)
    ax.scatter([0],[0],s=120,c='white',edgecolors=TEAL,lw=2.3,zorder=4)
    ax.scatter([0],[0],s=14,c=TEAL,zorder=5)
    ax.text(x,y,'All possible\ndifferences\nat h = ⅓ µm',ha='center',va='center',
            color=BLUE,weight='bold',fontsize=11.5,linespacing=1.45,zorder=5)
    ax.annotate(f'Spacing changes agree\nBoth gaps are {lo:.3f} µm',xy=(lo,hi),xytext=(-.31,.77),
                fontsize=11.3,color=RUST,weight='bold',va='center',linespacing=1.4,
                bbox=dict(facecolor='white',edgecolor='none',pad=1),
                arrowprops=dict(arrowstyle='-',color=RUST,shrinkB=7,lw=1.2))
    ax.annotate('Both movements\nagree only here',xy=(0,0),xytext=(-.31,-.61),
                fontsize=11.2,color=TEAL,weight='bold',va='center',linespacing=1.4,
                bbox=dict(facecolor='white',edgecolor='none',pad=1),
                arrowprops=dict(arrowstyle='-',color=TEAL,shrinkB=8,lw=1.2))
    ax.set_xlabel('Difference in facing movement (µm)',labelpad=9,color=INK,fontsize=12)
    ax.set_ylabel('Difference in far movement (µm)',labelpad=11,color=INK,fontsize=12)


def thresholds(fig, text, row, series):
    for x,c,filled,label in [(.534,RUST,False,'Spacing change'),(.724,TEAL,True,'Both movements')]:
        fig.add_artist(Line2D([x],[.694],transform=fig.transFigure,marker='o',markersize=9,
                       markerfacecolor=c if filled else 'white',markeredgecolor=c,markeredgewidth=2))
        text(x+.014,.694,label,11.8,c,True)
    ax = fig.add_axes([.641,.252,.30,.38])
    ax.set(xlim=(.20,1.0), ylim=(-.58,3.62), xticks=[.2,.4,.6,.8,1], yticks=[])
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0,pad=8,colors=MUTED,labelsize=11)
    ax.grid(axis='x',color=LINE,lw=.8,alpha=.9)
    ax.set_xlabel('Allowed spacing error h (µm)',color=INK,labelpad=10,fontsize=12)
    rows = [('Same example',(length(row,'prior'),length(row,'fixed_order'))),
            ('Narrow',series['narrow']), ('Wide',series['wide']), ('Lower',series['lower'])]
    for i,(name,(a,b)) in enumerate(rows):
        y = 3-i
        if name=='Wide':
            ax.axhspan(y-.38,y+.38,color='#e6f4ef',zorder=0)
        ax.text(-.38,y,name,transform=ax.get_yaxis_transform(),va='center',fontsize=11.7,
                color=TEAL if name=='Wide' else INK,weight='bold')
        if a<b:
            ax.annotate('',(b,y),(a,y),arrowprops=dict(arrowstyle='-|>',color=MUTED,
                        lw=1.8,shrinkA=9,shrinkB=8,mutation_scale=13))
            ax.text(a-.026,y,f'{a:.3f}',ha='right',va='center',fontsize=11.8,
                    color=RUST,weight='bold')
        ax.scatter([a],[y],s=150,color='white',edgecolors=RUST,lw=2,zorder=4)
        ax.scatter([b],[y],s=45 if a==b else 87,color=TEAL,zorder=5)
        ax.text(b+.031,y,f'{b:.3f}',va='center',fontsize=11.8,color=TEAL,weight='bold')
    ax.axhline(2.5,color=LINE,lw=1.2,xmin=-.38,clip_on=False)


def plot(folder: Path, destination: Path):
    row,series = inputs(folder)
    fig = plt.figure(figsize=(15.6,8.9))

    def text(x,y,label,size=12,color=INK,bold=False):
        fig.text(x,y,label,va='center',color=color,size=size,weight='bold' if bold else 'normal')

    for a,b,c,d in [(.04,.835,.96,.835),(.492,.16,.492,.795),(.04,.128,.96,.128)]:
        fig.add_artist(Line2D([a,c],[b,d],transform=fig.transFigure,color=LINE,lw=1))
    text(.04,.942,'Equal changes in spacing can hide two different movements',23.3,bold=True)
    text(.04,.879,'Compare outline movements along flight on the same modeled 9 mm map. Both signed changes in circulation must also agree.',13,MUTED)
    text(.04,.775,'Narrow   ·   17 → 21 compared with 0 → 23',14.7,bold=True)
    text(.525,.775,'When can the records first agree?',15.2,bold=True)
    example(fig,row)
    thresholds(fig,text,row,series)
    text(.04,.081,'The first match shifts from Narrow to Wide. At h = 0.500 µm each saved coordinate can be off by 0.250 µm.',12.7,TEAL,True)
    text(.04,.037,'The bound at each placement holds for all tested widths. Neither Upper map permits a circulation match. These bounds apply to the modeled records.',11.2,MUTED)
    fig.savefig(destination,dpi=128,facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder',type=Path)
    cli.add_argument('destination',type=Path)
    args = cli.parse_args()
    plot(args.folder,args.destination)
