"""R397. Two numerical comparisons of the same incompatible pair and counts on each map."""
import argparse
import csv
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from .plot_ring_flight import LINE
from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_order import RUST

LIGHT = '#bdd0d9'


def read(folder, table):
    with (folder/(table+'.csv')).open() as stream:
        return [r for r in csv.DictReader(stream) if r['problem']=='pairs']


def cases(ax, folder):
    rows = {(r['accurate'], r['orientation']): r for r in read(folder, 'orientations')
            if r['alert']=='1392'}
    ax.set(xlim=(-189, 151), ylim=(-.22, 4.2), yticks=[], xticks=[-150, -100, -50, 0, 50, 100, 150])
    ax.spines[:].set_visible(False)
    ax.tick_params(axis='x', length=0, colors=MUTED, labelsize=10, pad=7)
    ax.axvline(0, ls=(0, (4, 3)), color=INK, lw=1.1, zorder=1)
    ax.grid(axis='x', color=LINE, lw=.7, zorder=0)
    ax.set_xlabel('Difference between facing changes  ·  µm²/s', color=MUTED, fontsize=11, labelpad=9)
    white = dict(facecolor='white', edgecolor='none', pad=1.2)
    for j, direction, label, y, color in [('1428', 'both', '18 to 12', 2.45, RUST),
                                          ('1278', 'same', '3 to 12', .15, TEAL)]:
        row = rows[j, direction]
        if (row['case'], row['width_mm']) != ('narrow', '0.0') or F(row['far_gap']) > 0:
            raise ValueError('different example')
        x, p, q = (float(F(row['facing_'+k]))*1e6 for k in ('difference', 'separate', 'cost'))
        gap = abs(x)-4*q
        ax.text(-185, y+1.27, 'Compared with '+label, color=INK, weight='bold',
                size=11.7, bbox=white, va='center')
        verdict = f'Gap of {gap:.2f}' if gap > 0 else 'Zero still possible'
        ax.text(151, y+1.27, verdict, color=color, size=11.4, weight='bold',
                bbox=white, ha='right', va='center')
        for offset, cost, c in [(.64, p, '#829ea9'), (0., q, color)]:
            a, b = x-4*cost, x+4*cost
            ax.plot([a, b], [y+offset]*2, color=c, linewidth=4.2, solid_capstyle='butt')
            ax.plot([a, b], [y+offset]*2, color=c, marker='|', ms=13, mew=1.6, ls='none')
            ax.scatter(x, y+offset, edgecolors='white', color=c, s=68, lw=1.25, zorder=3)
    ax.axhline(1.91, color=LINE, lw=.8)


def counts(ax, folder):
    rows = [r for r in read(folder, 'summary') if r['method']=='signed' and r['case']!='all']
    ax.spines[:].set_visible(False)
    ax.set(xticks=[], yticks=[], xlim=(-85, 203), ylim=(-.6, len(rows)-.37))
    for h, r in enumerate(rows):
        y = len(rows)-1-h
        width = 'point' if r['width_mm']=='0.0' else r['width_mm']+' mm'
        ax.text(-83, y, r['case'].title(), fontsize=10.8, color=INK, va='center', weight='bold')
        ax.text(-6, y, width, fontsize=10.5, color=MUTED, va='center', ha='right')
        n, total = int(r['consistent']), int(r['separate'])
        ax.barh(y, total, height=.49, color=LIGHT)
        ax.barh(y, n, height=.49, color=TEAL)
        ax.text(201, y, f'{n} of {total}', color=INK, size=11, va='center', ha='right')
        if h in (1, 3, 6):
            ax.axhline(y-.5, lw=.7, color=LINE)


def plot(folder, dest):
    fig = plt.figure(figsize=(16., 8.65))
    def label(x, y, text, size=12., c=INK, bold=False):
        fig.text(x, y, text, va='center', fontsize=size, color=c, weight='bold' if bold else 'normal')
    def line(x, y, u, v):
        fig.add_artist(Line2D([x, u], [y, v], lw=1., color=LINE, transform=fig.transFigure))
    label(.04, .941, 'Shared slopes rule out 217 of the 594 apparent matches', 21.5, bold=True)
    label(.04, .881, 'Each comparison uses one incompatible pair of tracings and one pair with two accurate estimates. '
          'Both pairs come from the same map.', 12.6, MUTED)
    line(.04, .83, .96, .83)
    line(.51, .177, .51, .789)
    label(.04, .77, 'Can the facing changes agree?', 15.5, bold=True)
    label(.04, .708, 'Narrow point map   ·   Incompatible pair 9 to 21', 11.6, INK, True)
    label(.04, .659, 'Gray shows separate allowances. Color shows shared terms.', 11.2, MUTED)
    cases(fig.add_axes([.045, .29, .43, .318]), folder)
    label(.544, .77, 'How many matches remain possible?', 15.5, bold=True)
    label(.544, .708, 'Both sections together   ·   377 of 594', 11.6, TEAL, True)
    label(.544, .659, 'Dark bars show the matches that survive on each map.', 11.2, MUTED)
    counts(fig.add_axes([.541, .206, .423, .41]), folder)
    line(.04, .153, .96, .153)
    label(.04, .103, 'Equality requires zero in the range of differences. The far changes can agree in both examples. '
          'Each dot marks the central difference.', 11.2, MUTED)
    label(.04, .054, 'Each test uses the full fourfold numerical allowance. Different matches can require different values '
          'for the same terms.', 11.2, MUTED)
    fig.savefig(dest, dpi=132, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    options = parser.parse_args()
    plot(options.folder, options.destination)
