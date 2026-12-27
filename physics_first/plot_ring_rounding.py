"""Show the two facing movements on Wide and the exact interval of offsets."""
import argparse
from math import isclose, sqrt
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from .plot_ring_flight import BLUE, LINE, arrow
from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_movements import length
from .plot_ring_order import RUST
from .plot_ring_remainder import read


def inputs(folder):
    """Read only the archived geometry, endpoints, affine pieces and marks."""
    wide = read(folder, 'wide')
    a, = [r for r in wide if r['width_mm'] == '0.0' and
          length(r, 'lower') < 0 <= length(r, 'upper')]
    first, = [r for r in read(folder, 'geometry') if r['geometry'] == a['geometry']]
    if (len(wide) != 9 or any(r['facing_a'] == r['facing_b'] for r in wide) or
            [first[k] for k in ('first_a', 'second_a', 'second_b', 'first_b', 'order')]
            != ['13', '17', '23', '12', 'both']):
        raise ValueError('unexpected Wide control')
    start = length(first, 'inf')
    bands = {r['band']: tuple(map(int, r['marks'].split())) for r in read(folder, 'bands')}
    q = (0., -.5, .5, -sqrt(3)/2, sqrt(3)/2)
    pieces = []
    for r in read(folder, 'phases'):
        if (r['band'] not in first['bands'].split() or r['kind'] != 'open' or
                length(r, 'lo') >= 1 or length(r, 'hi') <= .5):
            continue
        m = bands[r['band']]
        i, j = (int(r[k].split()[0]) for k in ('lower_by', 'upper_by'))
        ends = [length(r, 'lo'), min(length(r, 'hi'), 1)]
        pieces.append([(d, q[i]-(m[i]+.5)*d, q[j]-(m[j]-.5)*d) for d in ends])
        if m != (0, -1, 0, -1, 1) or r['wrap'] != 'direct':
            raise ValueError('unexpected phase arc')
    points = []
    for left, right in sorted(pieces):
        if points and any(not isclose(x, y) for x, y in zip(points[-1], left, strict=True)):
            raise ValueError('phase gap')
        points.extend([left, right])
    if not (start == (1+sqrt(3))/4 and points[0][0] == start and isclose(points[0][1], points[0][2]) and
            points[-1][0] == 1 and any(l <= .75 <= h and
            a0+(a1-a0)*(.75-l)/(h-l) < .20 <= b0+(b1-b0)*(.75-l)/(h-l)
            for (l, a0, b0), (h, a1, b1) in pieces)):
        raise ValueError('missing interval or example')
    return points, bands[a['band']], bands[first['first_bands']]


def ruler(ax, delta, phi, marks):
    """Two arrows with a common middle mark. All coordinates use one scale."""
    ax.set_xlim(-1.19, 1.18)
    ax.set_ylim(-.42, 1.12)
    ax.set_axis_off()
    ticks = [phi+k*delta for k in range(-3, 4) if -1.09 <= phi+k*delta <= 1.09]
    ax.plot([-1.10, 1.10], [0, 0], color=MUTED, lw=1.4)
    for x in ticks:
        ax.plot([x, x], [-.06, .06], color=MUTED, lw=1.4)
        text = f'{x:.2f}'.replace('-', '−') if x else '0'
        ax.text(x, -.215, text, color=MUTED, fontsize=11.3, ha='center', va='center')
    left, mid, right = (phi+marks[i]*delta for i in (3, 2, 4))
    for x, name in zip((left, mid, right), ('Down', 'Right', 'Up'), strict=True):
        ax.plot([x, x], [.06, .92], color=LINE, lw=1.2, ls='--', zorder=0)
        ax.text(x, 1.015, name, color=INK, ha='center', va='center', size=11.8, weight='bold')
    for start, end, color, name in ((mid, left, RUST, '13 → 17'), (right, mid, TEAL, '23 → 12')):
        arrow(ax, (start, .33), (end, .33), color, width=2.7, scale=16)
        ax.scatter(start, .33, color=color, s=36)
        ax.text((start+end)/2, .79, name, color=color, size=11.5, ha='center', va='center')
        ax.text((start+end)/2, .555, f'−{start-end:.2f} µm', size=11.7, weight='bold',
                color=color, ha='center', va='center')


def window(ax, points):
    x, lower, upper = zip(*points)
    d, y = x[0], lower[0]
    ax.set(xlim=(.48, 1.015), ylim=(-.012, .478))
    ax.spines[:].set_visible(False)
    ax.set_xticks([.5, .6, .7, .8, .9, 1.])
    ax.set_yticks([0, .1, .2, .3, .4])
    ax.tick_params(length=0, pad=8, colors=MUTED, labelsize=11.3)
    ax.set_axisbelow(True)
    ax.grid(color=LINE, lw=.85)
    ax.fill_between(x, lower, upper, color='#d6efe9')
    ax.plot(x, upper, color=TEAL, lw=2.3)
    ax.plot(x, lower, color=TEAL, lw=2.0, ls=(0, (4, 3)))
    ax.plot(d, y, marker='o', mec=TEAL, mew=2, mfc='white', ms=8)
    ax.plot(.75, .20, marker='o', color=BLUE, mec='white', mew=1.3, ms=9)
    ax.annotate('(1 + √3)/4 µm\nlimit excluded', xy=(d, y), xytext=(.505, .225),
                arrowprops=dict(arrowstyle='-', color=TEAL, shrinkB=7), color=TEAL, size=11.7)
    ax.text(.745, .062, '0.75 µm example', color=BLUE, size=11.8, ha='center')
    ax.plot([.75, .75], [.088, .183], color=BLUE, lw=1.2)
    ax.text(.889, .225, 'Match', color=TEAL, weight='bold', ha='center', size=14)
    ax.text(.569, .365, 'No match', color=MUTED, size=12.5, ha='center')
    ax.set_xlabel('Distance between marks (µm)', color=INK, size=12.1, labelpad=10)
    ax.set_ylabel('Ruler offset (µm)', color=INK, size=12.1, labelpad=9)


def plot(folder: Path, destination: Path):
    points, half, example = inputs(folder)
    fig = plt.figure(figsize=(15, 8.6))

    def text(x, y, label, size=12, color=INK, bold=False):
        fig.text(x, y, label, va='center', ha='left', fontsize=size, color=color,
                 weight='bold' if bold else 'normal')

    def rule(x, y, u, v):
        fig.add_artist(Line2D([x, u], [y, v], transform=fig.transFigure, lw=1, color=LINE))

    text(.04, .94, 'How rounding the positions can hide a 1 µm difference', 23, INK, True)
    text(.04, .88, 'On the Wide grid, the facing outline moves from right to down in one pair and from up to right in the other. '
         'Both far outlines move alike.', 13, MUTED)
    rule(.04, .834, .96, .834)
    rule(.487, .13, .487, .80)
    text(.04, .776, '0.50 µm between marks', 15.4, INK, True)
    text(.04, .729, 'No offset works. This example uses zero offset.', 12.3, MUTED)
    ruler(fig.add_axes([.035, .516, .428, .178]), .5, 0., half)
    rule(.04, .49, .456, .49)
    text(.04, .438, '0.75 µm between marks', 15.4, BLUE, True)
    text(.04, .39, 'An offset of 0.20 µm gives two equal steps.', 12.3, MUTED)
    ruler(fig.add_axes([.035, .173, .428, .178]), .75, .2, example)
    text(.04, .14, 'Ruler labels show saved displacements along flight in µm.', 10.9, MUTED)
    text(.52, .776, 'Which offsets work for this comparison?', 15.4, INK, True)
    text(.52, .729, 'The solid edge is included. The dashed edge is excluded.', 12.1, MUTED)
    window(fig.add_axes([.587, .235, .363, .45]), points)
    rule(.04, .10, .96, .10)
    text(.04, .053, 'One velocity map, two pairs of drawings. Both signed circulation changes can agree within the numerical allowances. '
         'These are model results.', 11.3, MUTED)
    fig.savefig(destination, dpi=128, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
