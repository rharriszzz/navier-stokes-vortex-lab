"""Why a circulation change does not identify an error in estimated slowing."""
import argparse
from collections import Counter
import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from .plot_ring_map import INK, MUTED, RED, TEAL

PALE = '#dfebf0'
LINE = '#c5d5df'
BLUE = '#236392'
DIRECTIONS = {(-1, 0): 'Left', (1, 0): 'Right', (0, -1): 'Down', (0, 1): 'Up'}


def data(folder):
    def read(name):
        with (folder/(name+'.csv')).open() as f:
            return list(csv.DictReader(f))

    def point(r):
        return (r['case'], r['width_mm']) == ('lower', '0.0')

    counts = Counter()
    details = {}
    for r in read('pairs'):
        if r['model'] == 'paired':
            counts[r['decision'], int(r['resolved']) > 0] += 1
            if point(r) and r['group'] == 'facing_only':
                d = int(r['dx_um']), int(r['dz_um'])
                details[d] = r
    if sum(counts.values()) != 250 or details.keys() != DIRECTIONS.keys():
        raise ValueError('missing assignments')
    for r in read('summary'):
        if r['model'] == 'paired':
            for col, test in [('either', True), ('neither', False)]:
                if int(r[col]) != counts[r['decision'], test]:
                    raise ValueError('review counts')
    for r in read('loops'):
        if point(r) and r['side'] == 'facing':
            d = int(r['dx_um']), int(r['dz_um'])
            if d in details:
                row = details[d]
                row['delta'] = 1e3*float(r['change'])
                row['radius'] = 4e3*float(r['paired_cost'])
                if not (r['change'] == row['facing_change'] and
                        (abs(row['delta']) > row['radius']) == bool(int(row['resolved']))):
                    raise ValueError('review example')
    return counts, details


def plot(folder: Path, destination: Path):
    counts, details = data(folder)
    fig = plt.figure(figsize=(15.6, 7.9), facecolor='white')

    def label(x, y, s, size=11.5, color=INK, bold=False, ha='left'):
        fig.text(x, y, s, ha=ha, va='center', fontsize=size, color=color,
                 weight='bold' if bold else 'normal')

    def rule(x, y, u, v):
        fig.add_artist(Line2D([x, u], [y, v], color=LINE, transform=fig.transFigure, lw=1))

    def box(x, y, w, h, c):
        fig.add_artist(Rectangle((x, y), w, h, facecolor=c, transform=fig.transFigure))

    label(.04, .934, 'Circulation gives no clear warning in 36 of 100 misses', 23, bold=True)
    label(.04, .868, 'On ten modeled velocity maps, we compared each tracing with its correct position.  '
          'A miss means more than 1% error in the initial slowing.', 12.5, MUTED)
    rule(.04, .818, .96, .818)
    rule(.498, .205, .498, .768)
    label(.04, .755, 'All 250 pairs of outlines', 16, bold=True)
    label(.04, .702, 'Did circulation change clearly on at least one side?', 12, MUTED)
    for x, c, text in [(.04, BLUE, 'Yes'), (.135, PALE, 'No clear change')]:
        box(x, .622, .015, .025, c)
        label(x+.022, .635, text, 11, MUTED, True)
    for i, (key, name) in enumerate([('fail', 'Miss'), ('pass', 'Pass'), ('unresolved', 'Open')]):
        cy = .545-i*.126
        yes, no = counts[key, True], counts[key, False]
        label(.04, cy, name, 12.5, bold=True)
        label(.15, cy, f'{yes+no}', 12, MUTED, ha='right')
        width = .308
        first = width*yes/(yes+no)
        for x, length, n, fill, col in [(.165, first, yes, BLUE, 'white'),
                                        (.165+first, width-first, no, PALE, INK)]:
            box(x, cy-.037, length, .074, fill)
            label(x+length/2, cy, str(n), 13, col, True, 'center')
    label(.04, .209, 'Each bar spans one outcome. The numbers count pairs.', 10.8, MUTED)

    label(.525, .755, 'Moving just the facing outline', 16, bold=True)
    label(.525, .702, 'Lower grid placement, point readings, 1 µm per shift', 12, MUTED)
    label(.525, .626, 'Shift', 11.2, MUTED, True)
    label(.739, .626, 'Change in circulation  (10⁻³ mm²/s)', 11.2, MUTED, True, 'center')
    label(.958, .626, 'Error', 11.2, MUTED, True, 'right')
    ax = fig.add_axes([.589, .303, .291, .287])
    ax.set_xlim(-1.8, 1.2)
    ax.set_ylim(-.5, 3.5)
    ax.set_xticks([-1.5, -1, -.5, 0, .5, 1])
    ax.set_yticks([])
    ax.tick_params(axis='x', length=0, colors=MUTED, labelsize=10.8, pad=5)
    ax.spines[:].set_visible(False)
    ax.grid(axis='x', lw=.8, color=PALE)
    ax.axvline(0, color=MUTED, lw=1.5)
    for i, (d, name) in enumerate(DIRECTIONS.items()):
        r = details[d]
        y = .303+.287*(3.5-i)/4
        label(.525, y, name, 12, bold=True)
        color = BLUE if int(r['resolved']) else MUTED
        ax.errorbar(r['delta'], 3-i, xerr=r['radius'], fmt='o', color=color, lw=2.2,
                    ms=8.5, mfc=color if int(r['resolved']) else 'white', mew=1.7,
                    capsize=5, zorder=4)
        verdict = RED if r['decision'] == 'fail' else TEAL
        label(.958, y, f"{float(r['pct']):.3f}%".replace('-', '−'), 12, verdict, True, 'right')
    label(.525, .209, 'Whiskers show four times the paired numerical uncertainty.', 10.8, MUTED)
    rule(.04, .161, .96, .161)
    label(.04, .098, 'A shift down misses the target even though its interval crosses zero.  '
          'A shift right passes with a clear circulation change.', 12.5, bold=True)
    label(.04, .044, 'At release with a 9 mm gap. The correct tracing would need independent verification in water.',
          11.2, MUTED)
    fig.savefig(destination, dpi=140, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
