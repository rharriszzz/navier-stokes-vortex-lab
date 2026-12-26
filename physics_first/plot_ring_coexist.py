"""R398. Concrete two-equation witnesses, a three-way exclusion and map maxima."""
import argparse
import csv
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from .plot_ring_flight import LINE
from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_order import RUST

LIGHT = '#bfd1d9'
SOFT = '#e5f2ee'
WARM = '#faede7'


def load(folder, name, example=False):
    with (folder/(name+'.csv')).open() as stream:
        return [r for r in csv.DictReader(stream) if r['problem']=='pairs'
                and (not example or (r['case'],r['width_mm'],r['side'])==('wide','0.0','facing'))]


def cases(folder):
    forms = {int(r['equation']): list(map(int, r['coefficients'].split()))
             for r in load(folder, 'equations', True)}
    tests = {(int(r['first']), int(r['second'])): r for r in load(folder, 'ranges', True)}
    keys = (1,3,6)
    def dot(a, b):
        return sum(x*y for x,y in zip(a,b,strict=True))
    readings = []
    for i,j in combinations(keys,2):
        row = tests[i,j]
        x = list(map(F,row['values'].split()))
        values = [dot(forms[k],x)*10**6 for k in keys]
        if [k for k,x in zip(keys,values,strict=True) if x==0] != [i,j]:
            raise ValueError('wrong example')
        readings.append(values)
    earlier = Path(__file__).resolve().parents[1]/'docs/physics-first/r397'
    q = load_terms(earlier)
    a = [x+y-z for x,y,z in zip(*(forms[k] for k in keys), strict=True)]
    center = dot(a,[F(t['center']) for t in q])*10**6
    cost = 4*dot(map(abs,a),[F(t['cost']) for t in q])*10**6
    if center <= cost:
        raise ValueError('three-way exclusion lost')
    return readings, float(center), float(cost)


def load_terms(folder):
    with (folder/'terms.csv').open() as stream:
        return [r for r in csv.DictReader(stream) if (r['case'],r['width_mm'],r['side'])==('wide','0.0','facing')]


def interval(ax, center, cost):
    ax.set(xlim=(-.35, 15.35), ylim=(0,1), xticks=[0, 3, 6, 9, 12, 15], yticks=[])
    ax.spines[:].set_visible(False)
    ax.tick_params(axis='x', length=0, pad=1, colors=MUTED, labelsize=10)
    ax.grid(axis='x', color=LINE, lw=.9)
    ax.axvline(0, color=INK, lw=1.5)
    lo, hi = center-cost, center+cost
    ax.plot([lo,hi],[.43,.43], lw=5, color=RUST, solid_capstyle='butt')
    ax.plot([lo,hi],[.43,.43], ls='none', color=RUST, marker='|', mew=2, ms=15)
    ax.scatter(center,.43,color=RUST,edgecolors='white',s=82,zorder=3)
    ax.text(lo,.89,f'{lo:.3f}', color=RUST, weight='bold', ha='center', va='center', size=11)
    ax.text(hi,.89,f'{hi:.3f}', color=RUST, weight='bold', ha='center', va='center', size=11)
    ax.annotate('Gap from zero', xy=(lo/2,.43), color=INK, ha='center', va='bottom', fontsize=10.5)
    ax.plot([.16,lo-.22],[.27,.27],ls=(0,(3,2)),color=INK,lw=1.)


def bars(ax, rows):
    ax.set(xlim=(-.41,18.1), ylim=(-.7,10.72), yticks=[], xticks=[])
    ax.spines[:].set_visible(False)
    for x, txt, where in [(0,'Placement','left'), (4.9,'Width','right'), (13.3,'All matches','right'),
                          (17.95,'Disjoint','right')]:
        ax.text(x,10.28,txt,ha=where,va='center',color=MUTED,fontsize=10.9,weight='bold')
    ax.axhline(9.7,color=LINE,lw=1)
    for i,r in enumerate(rows):
        y = 9-i
        width = 'point' if r['width_mm']=='0.0' else r['width_mm']
        ax.text(0,y,r['case'].title(),va='center',color=INK,size=11.1,weight='bold')
        ax.text(4.9,y,width,va='center',ha='right',color=MUTED,size=10.8)
        old, new, a, b = [int(r[s]) for s in ('individual','joint_links','separate','joint_disjoint')]
        ax.barh(y,old*.045,left=5.3,height=.48,color=LIGHT)
        ax.barh(y,new*.045,left=5.3,height=.48,color=TEAL)
        ax.text(13.3,y,f'{old}  →  {new}',ha='right',va='center',color=INK,size=11.2)
        ax.text(17.95,y,f'{a}  →  {b}',ha='right',va='center',color=INK if a==b else RUST,
                weight='normal' if a==b else 'bold',size=11.2)
        if i in (1,3,6):
            ax.axhline(y-.5,color=LINE,lw=.8)


def plot(folder, dest):
    samples, center, cost = cases(folder)
    fig = plt.figure(figsize=(16.6, 9.3))
    def label(x, y, txt, size=12., c=INK, bold=False, ha='left'):
        fig.text(x, y, txt, va='center', ha=ha, fontsize=size, color=c, weight='bold' if bold else 'normal')
    def line(x,y,u,v):
        fig.add_artist(Line2D([x,u],[y,v],transform=fig.transFigure,lw=1.,color=LINE))
    label(.038,.942,'Three matches can work in pairs and still fail together',22,bold=True)
    label(.038,.882,'One match means that incompatible tracings and accurate tracings give the same two signed '
          'circulation changes on one velocity map.',12.8,MUTED)
    line(.038,.835,.962,.835)
    line(.497,.19,.497,.792)
    label(.038,.777,'Wide point map',15.8,bold=True)
    label(.038,.723,'A, B and C must each be zero for all three matches to hold.',11.6,MUTED)
    label(.038,.681,'Each row uses one set of numerical terms. Values in µm²/s.',11.6,MUTED)
    label(.04,.615,'Matches imposed',11.3,INK,True)
    cols = [.237, .329, .421]
    for x,txt in zip(cols,'ABC',strict=True):
        label(x,.615,txt,11.5,INK,True,'center')
    for i,(name,row) in enumerate(zip(('A and B','A and C','B and C'),samples,strict=True)):
        y = .558-.062*i
        label(.04,y,name,11.8,INK,True)
        for x,v in zip(cols,row,strict=True):
            fig.add_artist(Rectangle((x-.044,y-.027),.088,.054,facecolor=SOFT if v==0 else WARM,
                                     transform=fig.transFigure,edgecolor='none',zorder=-1))
            label(x,y,'0' if v==0 else f'{float(v):+.3f}'.replace('-','−'),12,TEAL if v==0 else RUST,True,'center')
    label(.038,.359,'Full range of A + B − C  ·  µm²/s',12.2,INK,True)
    interval(fig.add_axes([.046,.244,.412,.076]),center,cost)
    label(.528,.777,'How many can hold at once?',15.8,bold=True)
    label(.528,.723,'Read each row from individual to simultaneous limits.',11.6,MUTED)
    label(.528,.681,'Disjoint matches use each pair of tracings at most once.',11.6,MUTED)
    bars(fig.add_axes([.522,.194,.445,.433]),[r for r in load(folder,'summary') if r['case']!='all'])
    line(.038,.16,.962,.16)
    label(.038,.113,'The ten separate maxima sum to 274 matches, down from 377. For disjoint matches the sum falls from '
          '68 to 66. The two maxima can use different values.',11.2,INK,True)
    label(.038,.062,'Widths are in mm. Dark bars give the simultaneous count. These calculations use the full numerical '
          'allowances and give no experimental error rate.',11.2,MUTED)
    fig.savefig(dest,dpi=132,facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder',type=Path)
    cli.add_argument('destination',type=Path)
    options = cli.parse_args()
    plot(options.folder, options.destination)
