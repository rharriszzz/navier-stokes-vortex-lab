"""Draw the ten measured errors for each assignment and explain one subtraction."""
import argparse
import csv
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Circle
import numpy as np

from .plot_ring_map import GOLD, INK, MUTED, TEAL

PALE = '#cddde1'
GUIDE = '#718c9d'
BAND = '#e1f3ef'
PAIRS = [((0, -1), 'Down', 'Up'), ((-1, 0), 'Left', 'Right'), ((0, 0), 'None', 'None'),
         ((1, 0), 'Right', 'Left'), ((0, 1), 'Up', 'Down')]


def rows(folder, name):
    with (folder/(name+'.csv')).open() as stream:
        return [r for r in csv.DictReader(stream) if r['model'] == 'paired']


def offset(r):
    return int(r['dx_um']), int(r['dz_um'])


def signed(v):
    return f'{v:+.5f}'.replace('-', '−')


def example(folder):
    """The same facing shift with the far section down, then up."""
    pair, = [r for r in rows(folder, 'comparison') if r['case'] == 'lower' and
             r['width_mm'] == '0.0' and offset(r) == (0, -1)]
    down, = [r for r in rows(folder, 'response') if r['case'] == 'lower' and
             r['width_mm'] == '0.0' and offset(r) == (0, -1)]
    b = F(down['delta_far'])
    a = F(down['delta_facing'])
    if not (a > 0 > b and 0 < b+F(pair['far_span']) < a):
        raise ValueError('review the signed example')
    return float(a), float(b+F(pair['far_span'])), float(b)


def chart_data(folder):
    """Enclose both strict margin tests using the larger fourfold deviation."""
    groups = {off: [] for off, _, _ in PAIRS}
    margins = rows(folder, 'conditions')
    for row in rows(folder, 'summary'):
        branch = [q for q in margins if all(q[k] == row[k] for k in
                  ('case', 'width_mm', 'dx_um', 'dz_um'))]
        if {q['margin'] for q in branch} != {'lower', 'upper'}:
            raise ValueError('missing margin')
        radius = max(abs(F(q['center'])-F(q[k])) for q in branch for k in ('low', 'high'))
        p, = [F(q['center'])-1 for q in branch if q['margin'] == 'lower']
        lo, hi = p-4*radius, p+4*radius
        state = 'pass' if -1 < lo < hi < 1 else 'fail' if hi < -1 or lo > 1 else 'unresolved'
        if not (-2.5 < lo < hi < 1.1 and row['decision'] == state):
            raise ValueError('review display limits')
        groups[offset(row)].append((float(p), float(lo), float(hi), state))
    return groups


def sketch(fig, y, facing, far):
    """Show the same downward shift of the facing outline on a fixed grid."""
    ax = fig.add_axes([.043, y, .195, .166])
    ax.set(xlim=(-2.08, 2.08), ylim=(-1.23, 1.23), aspect='equal')
    ax.axis('off')
    for t in range(-4, 5):
        ax.axvline(.45*t, color=PALE, lw=.75, zorder=0)
    for t in range(-2, 3):
        ax.axhline(.45*t, color=PALE, lw=.75, zorder=0)
    color = GOLD if far < 0 else INK
    for x, v in [(-1., far), (1., facing)]:
        dz = -.48 if v > 0 else .48
        ax.add_patch(Circle((x, 0.), .66, fill=False, ec=GUIDE, lw=1.6, ls=(0, (3, 2))))
        ax.add_patch(Circle((x, dz), .66, fill=False, ec=color, lw=2.2))
        ax.plot(x, 0, 'o', ms=4, color=GUIDE)
        ax.annotate('', (x, dz), (x, 0), arrowprops=dict(arrowstyle='-|>', color=color,
                                                         lw=2., mutation_scale=15, shrinkB=0))
    fig.text(.247, y+.116, 'Facing minus far', size=10.6, color=MUTED)
    fig.text(.247, y+.060, signed(facing-far), size=16.5, color=color, weight='bold')


def plot(folder: Path, destination: Path):
    a, same, reverse = example(folder)
    groups = chart_data(folder)
    fig = plt.figure(figsize=(14.8, 8.4), facecolor='white')

    def text(x, y, label, size=11, color=INK, bold=False, ha='left'):
        fig.text(x, y, label, fontsize=size, color=color, ha=ha, va='center',
                 weight='bold' if bold else 'normal')

    def line(x, y, u, v):
        fig.add_artist(Line2D([x, u], [y, v], lw=1., color=PALE, transform=fig.transFigure))

    text(.043, .937, 'Opposite 1 µm shifts push 20 of 40 estimates past the 1% limit', 23, INK, True)
    text(.043, .88, 'Initial slowing of spreading   /   Two sections of the same ring   /   '
         '9 mm gap at release   /   Fixed velocity map', 12, MUTED)
    line(.043, .836, .957, .836)
    line(.384, .107, .384, .797)
    text(.043, .78, 'Why the changes add', 15, INK, True)
    text(.043, .728, 'Net flow change at the lower point reading (mm²/s)', 10.7, MUTED)
    for y, b, label, color in [(.483, same, 'Both outlines down', INK),
                               (.189, reverse, 'Far up, facing down', GOLD)]:
        text(.043, y+.186, label, 12, color, True)
        sketch(fig, y, a, b)
        text(.102, y-.019, 'Far', 10, MUTED, False, 'center')
        text(.179, y-.019, 'Facing', 10, MUTED, False, 'center')
        text(.102, y-.053, signed(b), 11, color, True, 'center')
        text(.179, y-.053, signed(a), 11, color, True, 'center')
    line(.043, .412, .357, .412)
    text(.043, .075, 'Dashed lines show the originals. Shifts enlarged.', 10.2, MUTED)

    text(.418, .78, 'Which shifts miss the target?', 15, INK, True)
    text(.418, .728, 'Each row shows ten estimates. The middle row uses the original outlines.', 11, MUTED)
    left, width = .542, .298
    ax = fig.add_axes([left, .225, width, .438])
    ax.set(ylim=(-.5, 4.5), xlim=(-2.5, 1.1))
    ax.axvspan(-1., 1., color=BAND, zorder=0)
    for x in (-2., -1., 0., 1.):
        ax.axvline(x, color=TEAL if abs(x) == 1 else GUIDE, lw=1.05,
                   ls=(0, (4, 2)) if abs(x) == 1 else '-', alpha=.85 if abs(x) == 1 else .5)
    ax.set_xticks([-2., -1., 0., 1.], ['−2%', '−1%', '0', '+1%'])
    ax.set_yticks([])
    ax.tick_params(axis='x', length=0, pad=7, labelsize=11, colors=MUTED)
    ax.spines[:].set_visible(False)
    for x, label in [(.418, 'Facing'), (.487, 'Far'), (.857, 'Result and range')]:
        text(x, .681, label, 10.5, MUTED, True)
    for i, (d, facing, far) in enumerate(PAIRS):
        y = 4-i
        values = groups[d]
        states = {r[3] for r in values}
        if len(values) != 10 or len(states) != 1 or 'unresolved' in states:
            raise ValueError('check individual outcomes')
        miss = 'fail' in states
        color = INK if d == (0, 0) else GOLD if miss else TEAL
        for v, (p, lo, hi, _) in zip(np.linspace(y+.355, y-.355, 10), values, strict=True):
            ax.plot([lo, hi], [v, v], lw=1.8, solid_capstyle='butt', color=color)
            ax.plot(p, v, 'o' if not miss else 'D', color=color, ms=1.8)
        centers = [p for p, *_ in values]
        low, high = min(centers), max(centers)
        label = f'{low:+.2f} to {high:+.2f}%'.replace('-', '−')
        fy = .225+.438*(y+.5)/5
        text(.418, fy, facing, 11.2, color, True)
        text(.487, fy, far, 11.2, color)
        text(.857, fy+.014, '10 miss' if miss else '10 pass', 11, color, True)
        text(.857, fy-.016, label, 10, MUTED)
        if i:
            ax.axhline(y+.5, color=PALE, lw=.8)
    text(.418, .13, 'Error as a percentage of the partner’s initial slowing', 12, INK, True)
    text(.418, .075, 'The green band marks ±1%. Each bar spans four times the numerical uncertainty either way.',
         10.4, MUTED)
    fig.savefig(destination, dpi=150, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
