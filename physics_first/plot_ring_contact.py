"""R401. Show four endpoint errors closing a gap and compare the ten maps."""
import argparse
from math import isclose
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from .plot_ring_flight import BLUE, LINE
from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_order import RUST
from .plot_ring_remainder import read


def signed(x, digits=3):
    return f'{x:+.{digits}f}'.replace('-', '−')


def example(fig, text, r):
    """Read the four signed errors and reverse their effect to get the original changes."""
    h = float(r['h_um'])
    common = float(r['common_um'])
    minus, plus = (set(r[k].split()) for k in ('minus', 'plus'))
    if (r['order'], r['weight'], len(minus), len(plus)) != ('same', '4', 2, 2) or minus & plus:
        raise ValueError('expected four distinct tracings')
    text(.038, .776, 'How the two readings meet', 15, bold=True)
    text(.038, .728, 'Narrow grid, point readings. Both circulation changes can already agree.', 11.4, MUTED)
    for x, label in [(.038, 'Tracings'), (.245, 'Start error'), (.342, 'End error'), (.448, 'End − start')]:
        text(x, .659, label, 11.1, MUTED, True, 'left' if x < .1 else 'center')
    ax = fig.add_axes([.047, .251, .425, .204])
    ax.set(xlim=(common-3.55*h, common+3.55*h), ylim=(0,1))
    ax.axis('off')
    ax.plot([common,common], [.12,.89], color=MUTED, lw=1.2, ls=(0,(3,3)))
    ax.text(common, .98, f'{signed(common)} µm', ha='center', va='center',
            color=INK, size=13.5, weight='bold')
    for k, name, y, color, label in [(0, 'a', .69, RUST, 'Incompatible'),
                                      (1, 'b', .20, TEAL, 'Both accurate')]:
        a, b = r['first_'+name], r['second_'+name]
        delta = [h if t in plus else -h if t in minus else 0 for t in (a,b)]
        change = delta[1]-delta[0]
        if not isclose(change, (2-4*k)*h):
            raise ValueError('incorrect signs')
        start = common-change
        row = .597-.070*k
        text(.038, row, f'{label}   {a} → {b}', 11.6, color, True)
        for x, v in zip((.245, .342, .448), [*delta, change], strict=True):
            text(x, row, signed(v, 4), 12, color, x==.448, 'center')
        ax.plot([common-2*h, common+2*h], [y,y], lw=1, color=LINE, zorder=0)
        ax.scatter([start], [y], color=color, s=58, zorder=3)
        ax.annotate('', (common,y), (start,y), arrowprops=dict(arrowstyle='-|>', lw=2.5,
                    mutation_scale=17, color=color, shrinkB=0))
        ax.text(start, y+.155, f'{signed(start)} µm', size=11.7, weight='bold',
                ha='center', va='center', color=color)
        ax.text((start+common)/2, y-.132, f'{signed(change)} µm', size=11.3,
                ha='center', va='center', color=color)
    text(.038, .211, f'Each error is about {h:.4f} µm. Together they close a {4*h:.3f} µm gap.', 12.2, bold=True)


def chart(fig, text, rows):
    """Mark each spacing-only bound and the bound with signed circulation."""
    sites = list(dict.fromkeys((r['case'],r['width_mm']) for r in rows))
    values = {(r['problem'], r['measurement'], r['case'], r['width_mm']):
              float(r['h_um']) if r['h_um'] else None for r in rows}
    if len(values) != 40 or len(sites) != 10:
        raise ValueError('incomplete map list')
    text(.530, .776, 'First match on each map', 15, bold=True)
    text(.530, .728, 'Error bound per tracing (µm)', 11.4, MUTED)
    text(.530, .659, 'Grid', 11.1, MUTED, True)
    text(.607, .659, 'Width (mm)', 11.1, MUTED, True, 'center')
    top, bottom = .634, .203
    height = top-bottom
    if any(v is not None and not 0 < v <= 1 for v in values.values()):
        raise ValueError('bound outside plot scale')
    for i, (site, width) in enumerate(sites):
        y = top-height*(i+.5)/len(sites)
        if not i or sites[i-1][0] != site:
            text(.530, y, site.title(), 11.2, INK, True)
        label = {'0.0': 'Point', '0.5': '0.500'}.get(width, width)
        text(.607, y, label, 11.1, MUTED, False, 'center')
    for problem, label, left in [('pairs','Two tracings',.660), ('original','Known original',.821)]:
        text(left+.070, .659, label, 11.6, INK, True, 'center')
        ax = fig.add_axes([left, bottom, .142, height])
        ax.set(xlim=(-.02, 1.48), ylim=(9.5,-.5))
        ax.axis('off')
        base, = {values[problem, 'position', *s] for s in sites}
        ax.axvline(base, color=INK, lw=1.35, ls=(0,(3,2)), zorder=3)
        for y, site in enumerate(sites):
            b = values[problem, 'combined', *site]
            ax.plot([0,1], [y,y], lw=1, color=LINE, zorder=0)
            if b is not None:
                ax.plot([base,b], [y,y], color=BLUE, lw=2)
                ax.scatter([b], [y], s=37, color=BLUE, marker='D', zorder=4)
            ax.text(1.47, y, 'None' if b is None else f'{b:.3f}', ha='right',
                    va='center', color=MUTED if b is None else BLUE, size=11.3, weight='bold')
        for x, s in ((0, '0'), (base, f'{base:.3f}'), (1, '1 µm')):
            ax.text(x, 10, s, color=INK if x == base else MUTED, ha='right' if x == 0 else 'center',
                    va='center', size=10.5, weight='bold' if x == base else 'normal')


def plot(folder: Path, destination: Path):
    rows = read(folder, 'summary')
    pair, = [r for r in read(folder, 'contacts') if r['problem'] == 'pairs'
             and r['measurement'] == 'combined' and (r['alert'], r['accurate']) == ('1285', '1500')]
    first, = [r for r in read(folder, 'totals') if r['problem'] == 'pairs'
              and r['measurement'] == 'combined']
    if pair['h_um'] != first['h_um'] or (pair['case'], pair['width_mm']) != ('narrow', '0.0'):
        raise ValueError('changed example')
    fig = plt.figure(figsize=(16.6, 9.3))

    def text(x, y, s, size=12, color=INK, bold=False, align='left'):
        fig.text(x, y, s, ha=align, va='center', size=size, color=color,
                 weight='bold' if bold else 'normal')

    def line(x, y, u, v):
        fig.add_artist(Line2D([x,u], [y,v], transform=fig.transFigure, color=LINE, lw=1))

    text(.038, .94, 'When can two different changes in spacing look the same?', 22, bold=True)
    text(.038, .883, 'Record the spacing between the facing and far outlines along flight. '
         'An error in a tracing follows it every time that tracing is used.', 12.5, MUTED)
    line(.038, .835, .962, .835)
    line(.500, .18, .500, .788)
    example(fig, text, pair)
    chart(fig, text, rows)
    fig.add_artist(Line2D([.747, .747], [.714, .742], transform=fig.transFigure,
                          color=INK, lw=1.35, ls=(0,(3,2))))
    text(.758, .728, 'Spacing alone', 11.1)
    fig.add_artist(Line2D([.848], [.728], transform=fig.transFigure, marker='D', color=BLUE,
                          markersize=7, linestyle='none'))
    text(.859, .728, 'With circulation', 11.1, BLUE)
    line(.038, .14, .962, .14)
    text(.038, .094, 'Subtract the start error from the end error. An error at a shared endpoint can cancel. '
         'With a known original the start error is zero.', 12.2, bold=True)
    text(.038, .047, 'Modeled 9 mm release. Rounded lengths in µm unless marked. None means the signed circulation changes '
         'cannot match. No camera tolerance follows.', 11.2, MUTED)
    fig.savefig(destination, dpi=132, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder', type=Path)
    cli.add_argument('destination', type=Path)
    options = cli.parse_args()
    plot(options.folder, options.destination)
