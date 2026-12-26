"""Display the strict two-point disagreements and the opposing vertical example."""
import argparse
from collections import Counter
import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from .plot_ring_map import INK, MUTED, RED, TEAL

PALE = '#e0ebf0'
LINE = '#c7d7df'
BLUE = '#236392'
EXAMPLE = ('narrow', '0.0')


def data(folder):
    def read(name):
        with (folder/(name+'.csv')).open() as f:
            return list(csv.DictReader(f))

    def site(row):
        return row['case'], row['width_mm']

    counts = {site(r): Counter() for r in read('scales')}
    cases = {}
    example = None
    for r in read('assignments'):
        if site(r) == EXAMPLE and r['model'] == 'paired' and r['index'] in ('19', '23'):
            cases[r['index']] = r
    for r in read('comparisons'):
        if r['model'] == 'paired' and r['two_points'] == 'above':
            if r['outcomes'] != 'pass_fail':
                raise ValueError('unexpected outcomes')
            counts[site(r)][int(r['resolved'])] += 1
            if site(r) == EXAMPLE and (r['first'], r['second']) == ('19', '23'):
                example = r
    a, b = cases['19'], cases['23']
    if not (example and (a['dz_um'], a['far_dz_um']) == ('-1', '1')
            and (b['dz_um'], b['far_dz_um']) == ('1', '-1') and example['resolved'] == '0'
            and float(a['pct']) < -1 < float(b['pct']) < 1):
        raise ValueError('review example')
    total, quiet = sum(sum(v.values()) for v in counts.values()), sum(v[0] for v in counts.values())
    if len(counts) != 10 or not all(v[0] for v in counts.values()):
        raise ValueError('review map totals')
    return counts, total, quiet, a, b, example


def plot(folder: Path, destination: Path):
    counts, total, quiet, a, b, example = data(folder)
    fig = plt.figure(figsize=(15.6, 8.35), facecolor='white')

    def label(x, y, s, size=11.5, c=INK, bold=False, align='left'):
        fig.text(x, y, s, color=c, ha=align, va='center', fontsize=size,
                 weight='bold' if bold else 'normal')

    def line(x, y, u, v):
        fig.add_artist(Line2D([x, u], [y, v], lw=1, color=LINE, transform=fig.transFigure))

    def rect(x, y, w, h, color):
        fig.add_artist(Rectangle((x, y), w, h, facecolor=color, transform=fig.transFigure))

    label(.04, .941, 'Two tracings can disagree sharply about the slowing', 22.7, bold=True)
    label(.04, .883, f'Of {total} comparisons more than two percentage points apart, {quiet} showed '
          'no clear difference in circulation on either side.', 13, MUTED)
    line(.04, .832, .96, .832)
    line(.503, .153, .503, .788)
    label(.04, .765, 'Large differences on all ten maps', 15.8, bold=True)
    label(.04, .704, 'Comparisons above two points, by map', 11.8, MUTED)
    for x, color, s in [(.04, BLUE, 'Neither side resolved'), (.277, PALE, 'At least one resolved')]:
        rect(x, .636, .015, .024, color)
        label(x+.022, .648, s, 10.8, MUTED, True)
    cap = max(sum(c.values()) for c in counts.values())
    for i, ((case, w), c) in enumerate(counts.items()):
        y = .583-i*.046
        if i and case != list(counts)[i-1][0]:
            line(.04, y+.023, .478, y+.023)
        total_here = sum(c.values())
        label(.04, y, case.title(), 11.4, bold=True)
        width = 'Point' if float(w) == 0 else f'{float(w):.5f}'.rstrip('0').ljust(5, '0')+' mm'
        label(.117, y, width, 10.8, MUTED)
        rect(.221, y-.014, .186*total_here/cap, .028, PALE)
        rect(.221, y-.014, .186*c[0]/cap, .028, BLUE)
        label(.478, y, f'{c[0]} of {total_here}', 10.9, BLUE, True, 'right')

    label(.53, .765, 'One example on the Narrow point map', 15.8, bold=True)
    label(.53, .704, 'Each tracing shifts both outlines by 1 µm.', 11.8, MUTED)
    label(.53, .637, 'Tracing', 10.9, MUTED, True)
    label(.68, .637, 'Facing', 10.9, MUTED, True)
    label(.784, .637, 'Far', 10.9, MUTED, True)
    label(.96, .637, 'Error in slowing', 10.9, MUTED, True, 'right')
    for idx, (name, r, color) in enumerate([('A', a, RED), ('B', b, TEAL)]):
        y = .58-.059*idx
        label(.53, y, name, 13.5, color, True)
        for x, k in [(.68, 'dz_um'), (.784, 'far_dz_um')]:
            label(x, y, '↓ Down' if r[k] == '-1' else '↑ Up', 12)
        label(.96, y, f"{float(r['pct']):+.3f}%".replace('-', '−'), 13, color, True, 'right')
    ax = fig.add_axes([.54, .326, .41, .142])
    ax.set_xlim(-2.6, 1.17)
    ax.set_ylim(0, 1)
    ax.set_yticks([])
    ax.set_xticks([-2, -1, 0, 1], ['−2%', '−1%', '0%', '+1%'])
    ax.tick_params(axis='x', colors=MUTED, length=0, pad=4, labelsize=11)
    ax.spines[:].set_visible(False)
    ax.axvspan(-1, 1, color='#e3f4ef')
    ax.text(0, .15, 'Within 1%', color=TEAL, size=10.8, ha='center')
    ax.axhline(.43, color=LINE)
    x1, x2 = [float(r['pct']) for r in (a, b)]
    for x, color in [(x1, RED), (x2, TEAL)]:
        ax.plot([x, x], [.43, .77], color=color, lw=1.1)
        ax.plot(x, .43, 'o', ms=10, color=color)
    ax.annotate('', xy=(x2, .77), xytext=(x1, .77),
                arrowprops=dict(arrowstyle='<->', color=INK, lw=1.4, shrinkA=1, shrinkB=1))
    ax.text((x1+x2)/2, .77, f"{float(example['delta_pct']):.3f} points", va='center', ha='center',
            size=12, weight='bold', color=INK, bbox=dict(facecolor='white', edgecolor='none', pad=3))
    label(.53, .227, 'Neither change in circulation clears the strict test.', 12.1, bold=True)
    label(.53, .174, 'The gap in slowing still exceeds 2.68 points after uncertainty.', 11.1, MUTED)
    line(.04, .125, .96, .125)
    label(.04, .067, 'Each map contributes 300 comparisons. Only the large disagreements are shown.  '
          'An unresolved difference may be nonzero.', 11.6, MUTED)
    fig.savefig(destination, dpi=140, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
