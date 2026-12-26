"""R391. Contrast the two sides and illustrate a shift that keeps their spacing."""
import argparse
import csv
from fractions import Fraction
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from .plot_ring_flight import BLUE, LINE
from .plot_ring_map import INK, MUTED, TEAL


def read(folder, name):
    with (folder/(name+'.csv')).open() as stream:
        return [r for r in csv.DictReader(stream) if r['model'] == 'direct']


def scale(ax, limits, ticks, reference):
    ax.spines[:].set_visible(False)
    ax.set_xlim(*limits)
    ax.set_xticks(ticks)
    ax.set_yticks([])
    ax.tick_params(axis='x', colors=MUTED, pad=7, labelsize=11.3, length=0)
    for tick in ticks:
        ax.axvline(tick, color=INK if tick == reference else LINE, lw=1.2 if tick == reference else .8,
                   ls=(0, (3, 3)) if tick == reference else '-', zorder=0)


def interval(ax, x, lo, hi, y, color, marker):
    ax.plot([lo, hi], [y, y], lw=1.5, color=color, zorder=2)
    ax.plot([lo, hi], [y, y], '|', mew=1.3, ms=8, color=color, zorder=3)
    ax.plot(x, y, marker, ms=7.8, mec='white', mew=.8, color=color, zorder=4)


def sections(ax, folder):
    data = [r for r in read(folder, 'vectors') if r['source'] in ('facing', 'far') and
            r['axis'] == 'flight']
    sites = list(dict.fromkeys((r['case'], r['width_mm']) for r in data))
    if len(sites) != 10:
        raise ValueError('map count')
    scale(ax, (58.4, 62.05), range(59, 63), 60)
    ax.set_ylim(-.7, 9.9)
    ax.text(60, 10.18, 'Circular prediction', ha='center', fontsize=11.2, color=INK)
    for i, (case, width) in enumerate(sites):
        y = 9-i
        tag = 'Point' if width == '0.0' else width+' mm'
        ax.text(58.26, y, tag, color=MUTED, va='center', ha='right', fontsize=10.7)
        if i == 0 or sites[i-1][0] != case:
            ax.text(57.29, y, case.title(), color=INK, weight='bold', va='center', fontsize=11.2)
        for side, color, marker in [('far', BLUE, 's'), ('facing', TEAL, 'o')]:
            r, = [r for r in data if (r['case'], r['width_mm'], r['source']) == (case, width, side)]
            interval(ax, float(Fraction(r['center'])), float(r['low']), float(r['high']), y,
                     color, marker)


def example(ax, folder):
    data = [r for r in read(folder, 'common') if r['case'] == 'narrow' and r['width_mm'] == '0.0'
            and r['first'] == '0' and r['x'] == '0']
    scale(ax, (-2.4, 2.4), range(-2, 3), 0)
    ax.set_ylim(-.45, 4.95)
    ax.axhline(2.23, lw=1., color=LINE)
    for y, z, name in [(3.47, '1', 'Both up'), (.6, '-1', 'Both down')]:
        r, = [r for r in data if r['z'] == z]
        ax.text(-2.4, y+1.12, name+'  ·  1 µm', color=INK, weight='bold', va='center', fontsize=12)
        for offset, k, color, marker in [(.32, 'odd', TEAL, 'o'), (-.58, 'even', BLUE, 's')]:
            x = 1000*float(Fraction(r[k]))
            e = 4000*float(Fraction(r[k+'_cost']))
            interval(ax, x, x-e, x+e, y+offset, color, marker)
            label = 'Reverses' if k == 'odd' else 'Unchanged'
            position = -.69 if k == 'even' else (-.17 if x > 0 else .17)
            ax.text(position, y+offset, f'{label}   {x:+.3f}'.replace('-', '−'),
                    ha='right' if x > 0 else 'left', va='center', fontsize=11.8, weight='bold',
                    color=color, bbox=dict(facecolor='white', edgecolor='none', pad=1.8))


def plot(folder: Path, destination: Path):
    fig = plt.figure(figsize=(15.7, 8.68))

    def label(x, y, s, size=12., c=INK, bold=False):
        fig.text(x, y, s, color=c, va='center', fontsize=size, weight='bold' if bold else 'normal')

    def line(x, y, u, v):
        fig.add_artist(Line2D([x, u], [y, v], lw=1., color=LINE, transform=fig.transFigure))

    label(.04, .94, 'Moving both outlines together can still change the reading', 21.4, bold=True)
    label(.04, .876, 'The facing section responds more strongly. Reversing a shared vertical shift '
          'reverses most of the change in flow.', 13.1, MUTED)
    line(.04, .824, .96, .824)
    line(.524, .134, .524, .779)
    label(.04, .758, 'Response along flight  ·  mm/s', 15.6, bold=True)
    label(.04, .701, 'Far side  ■', 12, BLUE, True)
    label(.145, .701, 'Facing side  ●', 12, TEAL, True)
    label(.278, .701, 'Same ten velocity maps', 11.9, MUTED)
    sections(fig.add_axes([.165, .258, .327, .347]), folder)
    label(.04, .166, 'The gap between the two responses is 2.35 to 2.42 mm/s.', 11.5, bold=True)
    label(.554, .758, 'Flow change  ·  10⁻³ mm²/s', 15.6, bold=True)
    label(.554, .701, 'Narrow placement, point values, far minus facing', 11.9, MUTED)
    example(fig.add_axes([.566, .258, .388, .381]), folder)
    label(.554, .166, 'The unchanged part is consistent with zero.', 11.5, bold=True)
    line(.04, .116, .96, .116)
    label(.04, .067, 'Whiskers include four times the direct numerical allowance. On the left, '
          'each row gives the placement and averaging width. On the right, both shifts start at the original outlines.',
          10.9, MUTED)
    fig.savefig(destination, dpi=132, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
