"""Show all 25 decisions and how a misplaced second trace can hide a miss."""
import argparse
import csv
from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from .plot_ring_map import GOLD, INK, MUTED, RED, TEAL

D, L, O, R, U = (0, -1), (-1, 0), (0, 0), (1, 0), (0, 1)
ORDER = {D: 'Down', L: 'Left', O: 'Fixed', R: 'Right', U: 'Up'}
PALE = '#cedde3'
PASS, MISS, OPEN = '#d9f1ec', '#fbe2d9', '#ffefc9'


def rows(folder, name):
    with (folder/(name+'.csv')).open() as f:
        for row in csv.DictReader(f):
            if row['model'] == 'paired':
                pair = tuple((int(row[p+'dx_um']), int(row[p+'dz_um'])) for p in ('', 'far_'))
                yield pair, row


def chart_data(folder):
    counts = {k: Counter() for k in product(ORDER, repeat=2)}
    example = {}
    seen = set()
    for k, r in rows(folder, 'summary'):
        site = r['case'], r['width_mm']
        if (k, site) in seen:
            raise ValueError('duplicate observation')
        seen.add((k, site))
        counts[k][r['decision']] += 1
        if site == ('lower', '0.0'):
            example[k] = float(r['pct'])
    if len(seen) != 250 or len(example) != 25:
        raise ValueError('missing measurement')
    matrix = list(rows(folder, 'pairs'))
    if len(matrix) != 25 or {k for k, _ in matrix} != counts.keys():
        raise ValueError('incomplete decision matrix')
    for k, r in matrix:
        expected = (int(r['passes']), int(r['misses']), int(r['unresolved']))
        actual = tuple(counts[k][s] for s in ('pass', 'fail', 'unresolved'))
        if actual != expected or actual not in ((10, 0, 0), (0, 10, 0), (9, 0, 1)):
            raise ValueError('review the decision matrix')
    entry, = [r for k, r in rows(folder, 'cancellation') if k == (L, D)
              and (r['case'], r['width_mm']) == ('lower', '0.0')]
    x, y = (float(F(entry[k])) for k in ('facing_points', 'far_points'))
    if not (entry['hides_single_miss'] == 'True' and
            -1.55 < example[L, O] < -1 < example[O, O] < example[L, D] < example[O, D] < 0
            and abs(example[L, O]-example[O, O]-x) < 1e-12
            and abs(example[L, D]-example[L, O]-y) < 1e-12):
        raise ValueError('review the example')
    return counts, example, x, y


def signed(v):
    return f'{v:+.3f}'.replace('-', '−')


def plot(folder: Path, destination: Path):
    counts, example, x, y = chart_data(folder)
    fig = plt.figure(figsize=(15.6, 8.4), facecolor='white')

    def label(x, y, s, size=11, color=INK, bold=False, ha='left'):
        fig.text(x, y, s, ha=ha, va='center', fontsize=size, color=color,
                 weight='bold' if bold else 'normal')

    def rule(x, y, u, v):
        fig.add_artist(Line2D([x, u], [y, v], color=PALE, transform=fig.transFigure, lw=1.1))

    label(.04, .938, 'One misplaced outline can push the estimate past 1% error', 23, INK, True)
    label(.04, .879, 'At a 9 mm gap, shifting just one outline by 1 µm led to 40 misses in 80 tests.  '
          'The modeled velocities stayed fixed.', 13, MUTED)
    rule(.04, .832, .96, .832)
    rule(.581, .108, .581, .788)
    label(.04, .773, 'All 25 pairs of outline positions', 16, INK, True)
    label(.04, .718, 'Each cell counts ten estimates of the partner’s initial slowing.', 11.8, MUTED)
    left, top, w, h = .112, .569, .0885, .082
    label(left+2.5*w, .659, 'Far outline', 12.5, INK, True, 'center')
    label(.04, .608, 'Facing', 11.5, MUTED, True)
    for j, (b, name) in enumerate(ORDER.items()):
        label(left+(j+.5)*w, .608, name, 11.5, INK if b == O else MUTED, True, 'center')
    for i, (a, name) in enumerate(ORDER.items()):
        cy = top-(i+.5)*h
        label(.04, cy, name, 11.5, INK if a == O else MUTED, True)
        for j, b in enumerate(ORDER):
            cx = left+(j+.5)*w
            n = counts[a, b]
            if n['unresolved']:
                fill, color, title = OPEN, GOLD, '9 pass'
                label(cx, cy-.016, '1 open', 10.2, GOLD, False, 'center')
            elif n['fail']:
                fill, color, title = MISS, RED, '10 miss'
            else:
                fill, color, title = PASS, TEAL, '10 pass'
            edge = INK if (a == O) != (b == O) else 'none'
            fig.add_artist(Rectangle((cx-w/2+.002, cy-h/2+.004), w-.004, h-.008,
                                     facecolor=fill, edgecolor=edge, lw=1.35,
                                     transform=fig.transFigure, zorder=0))
            label(cx, cy+(.013 if n['unresolved'] else 0), title, 11.6, color, True, 'center')
    label(.04, .108, 'Boxes mark shifts of one trace alone. Both stay fixed in the center.', 11, INK)
    label(.04, .063, 'Both open cases use point readings at the Lower placement.', 10.8, MUTED)

    label(.609, .773, 'A second error can hide the first', 16, INK, True)
    label(.609, .718, 'One example at Lower, using point readings', 11.8, MUTED)
    label(.609, .647, 'Outline shifts', 11, MUTED, True)
    label(.96, .647, 'Error', 11, MUTED, True, 'right')
    ax = fig.add_axes([.722, .298, .17, .30])
    ax.set(xlim=(-1.6, .04), ylim=(-.5, 3.5))
    ax.spines[:].set_visible(False)
    ax.set_yticks([])
    ax.axvspan(-1.6, -1, color=MISS, alpha=.6)
    ax.axvspan(-1, 0, color=PASS, alpha=.65)
    ax.axvline(-1, color=RED, lw=1.3, ls=(0, (4, 3)))
    ax.axvline(0, color=MUTED, lw=.9)
    ax.set_xticks([-1.5, -1, -.5, 0], ['−1.5%', '−1%', '−0.5%', '0'])
    ax.tick_params(axis='x', length=0, pad=7, labelsize=10.5, colors=MUTED)
    for i, (k, title) in enumerate([((O, O), 'Neither'), ((L, O), 'Facing left'),
                                    ((O, D), 'Far down'), ((L, D), 'Both shifts')]):
        pct = example[k]
        color = RED if pct < -1 else INK if i == 0 else TEAL
        fy = .298+.30*(3.5-i)/4
        label(.609, fy, title, 11.6, color, i != 0)
        label(.96, fy, signed(pct)+'%', 11.5, color, True, 'right')
        ax.plot([pct, 0], [3-i, 3-i], color=color, lw=2, alpha=.6)
        ax.plot(pct, 3-i, marker='D' if pct < -1 else 'o', color=color, ms=4 if i == 0 else 7)
    label(.609, .194, 'Change in error, in percentage points', 11.7, INK, True)
    label(.609, .132, 'Facing left', 11, MUTED)
    label(.738, .132, 'Far down', 11, MUTED)
    label(.865, .132, 'Combined', 11, MUTED)
    for xx, v, color in [(.609, x, RED), (.738, y, TEAL), (.865, x+y, INK)]:
        label(xx, .077, signed(v), 16, color, True)
    label(.701, .077, '+', 15, MUTED)
    label(.831, .077, '=', 15, MUTED)
    fig.savefig(destination, dpi=150, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
