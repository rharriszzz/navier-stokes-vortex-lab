"""R389. Changes in resolving circulation on the same ten velocity maps."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from .plot_ring_map import INK, MUTED, RED, TEAL

LINE = '#c9d9df'
BLUE = '#246995'
LIGHT = '#bad3e2'


def data(folder):
    def read(name):
        with (folder/(name+'.csv')).open() as stream:
            return list(csv.DictReader(stream))

    rows = [r for r in read('comparisons') if r['band'] == 'incompatible']
    if not all(r['old_band'] == r['band'] for r in rows):
        raise ValueError('different population')
    old, direct = (Counter(int(r[name]) for r in rows) for name in ('old_resolved', 'resolved'))
    examples = {r['case']: r for r in read('sections') if r['side'] == 'facing'
                and r['quantity'] == 'loop' and r['first'] == '3' and r['second'] == '4'
                and r['width_mm'] == '0.0'}
    return len(rows), old, direct, examples


def plot(folder: Path, destination: Path):
    total, old, direct, examples = data(folder)
    fig = plt.figure(figsize=(15.5, 8.2), facecolor='white')

    def text(x, y, s, size=12, color=INK, bold=False, ha='left'):
        fig.text(x, y, s, color=color, ha=ha, va='center', fontsize=size,
                 weight='bold' if bold else 'normal')

    def line(x, y, u, v):
        fig.add_artist(Line2D([x, u], [y, v], lw=1, color=LINE, transform=fig.transFigure))

    text(.04, .94, 'A direct check reveals more changes in circulation', 22.6, bold=True)
    text(.04, .877, f'For {total} pairs of tracings at least one estimate of slowing must miss by '
         f'more than 1%. In {direct[0]} pairs, neither circulation change is clear.', 12.8, MUTED)
    line(.04, .818, .96, .818)
    line(.491, .167, .491, .776)
    text(.04, .751, 'How many outlines give a warning?', 15.3, bold=True)
    text(.04, .693, 'Same tracings, two uncertainty calculations', 11.6, MUTED)
    ax = fig.add_axes([.04, .337, .413, .287])
    ax.set_xlim(0, total)
    ax.set_ylim(0, 2)
    ax.axis('off')
    for y, counts, title in [(1.35, old, 'Through the original outline'),
                              (.33, direct, 'Direct comparison')]:
        ax.text(0, y+.32, title, color=INK, size=12.4, weight='bold')
        x = 0
        for n, color in enumerate([RED, LIGHT, BLUE]):
            ax.barh(y, counts[n], .49, left=x, color=color, edgecolor='white')
            ax.text(x+counts[n]/2, y, str(counts[n]), color=INK if n == 1 else 'white',
                    size=12.4, weight='bold', ha='center', va='center')
            x += counts[n]
    for x, color, t in [(.04, RED, 'Neither'), (.19, LIGHT, 'One'), (.32, BLUE, 'Both')]:
        fig.add_artist(Line2D([x, x+.016], [.283, .283], lw=10, solid_capstyle='butt',
                              color=color, transform=fig.transFigure))
        text(x+.023, .283, t, 11.3, MUTED, True)
    text(.04, .202, f'The direct check resolves a change in {old[0]-direct[0]} more pairs.',
         11.5, TEAL, True)

    text(.525, .751, 'Why the decision can change', 15.3, bold=True)
    text(.525, .693, 'Facing circulation change on two point maps (µm²/s)', 11.6, MUTED)
    ax = fig.add_axes([.635, .345, .315, .284])
    ax.set_xlim(-1470, 850)
    ax.set_ylim(-.25, 3.8)
    ax.spines[:].set_visible(False)
    ax.set_xticks([-1200, -800, -400, 0, 400, 800])
    ax.tick_params(axis='x', length=0, labelsize=10.5, colors=MUTED, pad=5)
    ax.set_yticks([])
    ax.axvline(0, color=INK, lw=1.3, ls=(0, (3, 3)))
    for i, name in enumerate(['narrow', 'lower']):
        r = examples[name]
        gap = float(F(r['delta']))*1e6
        y = 3.31-2.07*i
        ax.text(-1540, y-.335, name.title(), ha='right', va='center', color=INK,
                size=11.6, weight='bold')
        for j, (key, color) in enumerate([('paired', '#8098a6'), ('direct', TEAL)]):
            margin = 4*float(r[key])*1e6
            is_clear = abs(gap) > margin
            if is_clear != (i == 0 and j == 1):
                raise ValueError('review examples')
            mark = y-.67*j
            ax.errorbar(gap, mark, xerr=margin, color=color, lw=2.8, capsize=5.3,
                        capthick=2.1, marker='o', markersize=7.4)
    for x, color, t in [(.525, '#8098a6', 'Through original'), (.766, TEAL, 'Direct')]:
        fig.add_artist(Line2D([x, x+.026], [.254, .254], lw=3.2, color=color,
                              transform=fig.transFigure))
        text(x+.035, .254, t, 11.2, MUTED, True)
    text(.525, .202, 'Only the direct interval at Narrow excludes zero.', 11.5, TEAL, True)
    line(.04, .139, .96, .139)
    text(.04, .089, 'The examples reverse the same two vertical offsets. Dots show signed changes. '
         'Bars extend four numerical allowances either way.', 11.2, MUTED)
    text(.04, .049, 'The velocity maps and central estimates are unchanged. '
         'An interval that includes zero leaves the difference unresolved.', 11.2, MUTED)
    fig.savefig(destination, dpi=135, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
