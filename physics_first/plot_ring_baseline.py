"""Two equal movements with different starting heights on Narrow."""
import argparse
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch

from .plot_ring_flight import LINE
from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_order import RUST
from .plot_ring_remainder import read


def plot(folder: Path, destination: Path):
    row, = [r for r in read(folder,'narrow') if r['mode']=='fixed' and r['kept']=='facing'
            and int(r['gaps']) and F(r['amount'])==F(-3,10)]
    geom, = [r for r in read(folder,'geometry') if r['signed']=='3']
    if row['gaps_a']!=row['gaps_b'] or row['gaps_a']!='1+1' or not int(row['conflict']):
        raise ValueError('expected equal reference readings')
    fig = plt.figure(figsize=(13.8, 8.1))

    def text(x, y, s, size=12, color=INK, bold=False, ha='center', clear=False):
        fig.text(x, y, s, ha=ha, va='center', size=size, color=color,
                 weight='bold' if bold else 'normal',
                 bbox=dict(facecolor='white',edgecolor='none',pad=1.5) if clear else None)

    def line(a, b, c, d, color=LINE, lw=1, ls='-'):
        fig.add_artist(Line2D((a,c), (b,d), transform=fig.transFigure, color=color, lw=lw, ls=ls))

    def y(k):
        return .567+.094*k

    def arrow(x, start, end, color):
        fig.add_artist(FancyArrowPatch((x,y(start)), (x,y(end)), arrowstyle='-|>', mutation_scale=22,
                                       transform=fig.transFigure, lw=3.1, color=color,
                                       shrinkA=0, shrinkB=0, zorder=4))
        fig.add_artist(Line2D((x,), (y(start),), transform=fig.transFigure, marker='o', ms=11,
                              mfc=color, mec='white', mew=1.6, zorder=5))
        text(x+.02,y(start),str(start).replace('-','−'),12.8,color,True,'left',clear=True)

    text(.04,.937,'The same movements can start at different heights',21,INK,True,'left')
    text(.04,.871,'Narrow   ·   Marks every 0.8 µm   ·   Both reference gaps occupy one step. '
         'Each arrow starts at a dot and ends at the second drawing.',11.8,MUTED,ha='left')
    line(.04,.822,.96,.822)
    line(.50,.173,.50,.785)
    for x,side,title,color in [(.264,'a','Incompatible estimates',RUST),(.735,'b','Accurate estimates',TEAL)]:
        start,end = [tuple(map(int,row[label+'_'+side].split())) for label in ('start','end')]
        if tuple(q-p for p,q in zip(start,end)) != (2,-1):
            raise ValueError('unexpected movement')
        text(x,.773,f"{title}     {geom['start_'+side]} → {geom['end_'+side]}",14.5,color,True)
        for k in (-2,-1,0,1):
            line(x-.139,y(k),x+.164,y(k),MUTED if k==0 else LINE,1.35 if k==0 else 1,
                 (0,(4,3)) if k==0 else '-')
            text(x-.163,y(k),str(k).replace('-','−'),11.5,MUTED)
        for j,(side_x,label) in enumerate(((x-.071,'Facing'),(x+.086,'Far'))):
            text(side_x,.718,label,12.6,INK,True)
            arrow(side_x,start[j],end[j],color)
        text(x,.305,'Starting count on facing side minus starting count on far side',10.7,MUTED)
        f,b=start
        rhs=f'({b})' if b<0 else str(b)
        text(x,.24,f'{f} − {rhs} = {f-b} step{"s" if f-b!=1 and f-b!=-1 else ""}'.replace('-','−'),
             17,color,True)
    line(.04,.156,.96,.156)
    text(.04,.101,'Both facing outlines move up two steps. Both far outlines move down one. '
         'The two starting differences are one step apart.',11.9,INK,True,'left')
    text(.04,.048,'Counts are relative to the center reference mark on each side (dashed line). '
         'The example assumes a common reference shift of −0.3 µm.',11.1,MUTED,ha='left')
    fig.savefig(destination,dpi=128,facecolor='white')
    plt.close(fig)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('destination',type=Path)
    args=parser.parse_args()
    plot(args.folder,args.destination)
