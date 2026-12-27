"""Where unequal reference shifts permit a matching record, with both gap pairs saved."""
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
    names={r['case_id']:(int(r['need']),r['mode']) for r in read(folder,'cases')
           if r['family']=='AB' and r['kept']=='both' and r['gaps']=='1'}
    rows=read(folder,'envelope')
    fig=plt.figure(figsize=(14,8))
    def text(x,y,s,size=12,color=INK,bold=False,ha='left'):
        fig.text(x,y,s,ha=ha,va='center',size=size,color=color,weight='bold' if bold else 'normal')

    text(.046,.932,'How far can the two reference centers be off?',21,bold=True)
    text(.046,.864,'Keep both starting heights, both gap counts on each side and all four movements. '
         'A conflict needs a bound strictly above the line.',12,MUTED)
    for x,name,color in [(.055,'Both explanations use the same shifts',RUST),
                         (.475,'The explanations can use different shifts',TEAL)]:
        fig.add_artist(Line2D([x,x+.032],[.785,.785],transform=fig.transFigure,color=color,lw=3.4))
        text(x+.043,.785,name,12,color,True)
    for need,left in ((1,.085),(2,.566)):
        ax=fig.add_axes([left,.275,.386,.37])
        title='36 conflicts one step apart' if need==1 else '20 conflicts two steps apart'
        text(left,.702,title,14,INK,True)
        ax.set(xlim=(.656,1.009),ylim=(-.019,.461))
        ax.spines[:].set_visible(False)
        ax.set_xticks([2/3,.75,.8,.9,1],['⅔','0.75','0.8','0.9','1'])
        ax.set_yticks([0,.1,.2,.3,.4],['0','0.1','0.2','0.3','0.4'])
        ax.tick_params(length=0,pad=6,colors=MUTED,labelsize=11.2)
        ax.grid(axis='y',color=LINE,lw=1)
        ax.set_xlabel('Mark spacing (µm)',labelpad=12,color=INK,fontsize=12)
        if need==1:
            ax.set_ylabel('Bound on each shift (µm)',labelpad=10,color=INK,fontsize=12)
        for mode,color in [('common',RUST),('separate',TEAL)]:
            matches=[r for r in rows if names.get(r['case_id'])==(need,mode) and r['path']]
            if not matches:
                if need!=2 or mode!='common':
                    raise ValueError('missing family')
                continue
            endpoints=set()
            points=set()
            for r in matches:
                lo,hi=F(r['lower']),F(r['upper'])
                a,b=F(r['constant']),F(r['slope'])
                coords=[(1/(1+x),(a+b*x)/(1+x)) for x in (lo,hi)]
                if lo==hi:
                    points.add(coords[0])
                else:
                    endpoints.update(coords)
                    xs,ys=zip(*coords)
                    ax.plot(list(map(float,xs)),list(map(float,ys)),color=color,lw=3.35,zorder=4)
            for x,y in sorted(endpoints-points):
                ax.plot(float(x),float(y),'o',ms=8,mfc='white',mec=color,mew=2,zorder=6)
        if need==1:
            ax.text(.674,.37,'The three signed conflicts\nare in this group.',color=INK,fontsize=11.5,va='top')
            ax.text(.672,.263,'A shared pair can match\nonly above 0.8 µm.',
                    color=RUST,fontsize=11.3,va='top')
        else:
            ax.text(.99,.37,'No match with\nthe same shifts.',ha='right',va='top',color=RUST,fontsize=11.5)
            ax.text(.809,.431,'No match at 0.8 µm',color=TEAL,fontsize=11.2,va='center')
    fig.add_artist(Line2D([.046,.955],[.139,.139],transform=fig.transFigure,color=LINE,lw=1))
    text(.046,.091,'Open circles exclude that spacing. Where a line is absent, no allowed bound gives a conflict for that group.',
         11.8,INK,True)
    text(.046,.044,'Each center can shift by up to half the mark spacing. In each explanation the two shifts stay fixed between drawings.',
         11.5,MUTED)
    fig.savefig(destination,dpi=128,facecolor='white')
    plt.close(fig)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('destination',type=Path)
    args=parser.parse_args()
    plot(args.folder,args.destination)
