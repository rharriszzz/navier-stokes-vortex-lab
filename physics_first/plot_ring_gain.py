"""Plot the signed contributions and inclusive gain allowances from the R380 archive."""
import argparse
import csv
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

from .plot_ring_map import INK, MUTED, RED, TEAL


def plot(folder: Path, destination: Path) -> None:
    def table(name):
        with (folder/(name+'.csv')).open() as stream:
            return list(csv.DictReader(stream))

    rows = table('components')
    summary = table('summary')
    bounds = {(r['case'], r['width_mm'], r['model']): F(r['sufficient_ppm'])
              for r in summary if r['outcome'] == 'sufficient'}
    if len(rows) != 10 or len(bounds) != len(summary) or len(bounds) != 20:
        raise ValueError('expected two resolved bounds for each of ten readings')
    shared, separate = [[float(bounds[r['case'], r['width_mm'], model]) for r in rows]
                        for model in ('shared', 'separate')]
    first = shared.index(min(shared))
    if first != separate.index(min(separate)) or rows[first]['width_mm'] != '0.0':
        raise ValueError('check the limiting reading')
    x, z = (float(F(rows[first]['exact_'+axis])/100_000) for axis in ('x', 'z'))
    if not 0 < x+z < x < x-z < .012:
        raise ValueError('check the direction and size of the two contributions')

    fig = plt.figure(figsize=(14, 8.1), facecolor='white')
    pale = '#d9e4e8'

    def label(left, y, text, size=11, color=INK, bold=False, align='left'):
        fig.text(left, y, text, color=color, fontsize=size, ha=align, va='center',
                 weight='bold' if bold else 'normal')

    def rule(left, right, y):
        fig.add_artist(plt.Line2D([left, right], [y, y], color=pale, lw=1))

    label(.04, .937, 'Why the two velocity scales matter at a 9 mm gap', 22, bold=True)
    label(.04, .879, 'A shared scale error partly cancels. Opposite errors can move the '
          'estimate of initial slowing about 11.5 times as far.', 12.5, MUTED)
    rule(.04, .96, .831)
    label(.04, .773, 'How the errors combine', 14, bold=True)
    label(.04, .723, f'{rows[first]["case"].capitalize()} placement, point readings', 11, MUTED)
    label(.46, .773, 'Sufficient bounds for each reading', 14, bold=True)
    label(.46, .723, 'Parts per million (ppm) of the velocity scale', 11, MUTED)

    # Positive distance to the right means a larger underestimate.
    ax = fig.add_axes([.055, .265, .35, .408])
    ax.set(xlim=(0, .012), ylim=(0, 2), yticks=[])
    ax.spines[:].set_visible(False)
    ax.set_xticks([0., .003, .006, .009, .012], ['0', '0.003', '0.006', '0.009', '0.012'])
    ax.tick_params(axis='x', labelsize=10, labelcolor=MUTED, length=0, pad=6)
    ax.grid(axis='x', color=pale, linewidth=.8)
    ax.set_axisbelow(True)
    for y, sign, title in [(1.58, 1, 'Both scales are 10 ppm low'),
                           (.58, -1, 'x scale 10 ppm low, z scale 10 ppm high')]:
        end = x+sign*z
        ax.text(0., y+.28, title, fontsize=11, weight='bold', color=INK, va='center')
        ax.plot([x, x], [y-.26, y], color='#90aab6', lw=1.1)
        for start, stop, h, color, name in [(0., x, y, INK, 'Horizontal (x)'), (x, end, y-.26, MUTED, 'Vertical (z)')]:
            ax.add_patch(FancyArrowPatch((start, h), (stop, h), arrowstyle='-|>',
                         mutation_scale=16, color=color, lw=2.5, shrinkA=0, shrinkB=0))
            ax.text((start+stop)/2, h+.049, name, color=color, fontsize=10.5,
                    ha='center', va='bottom', weight='bold')
        color = TEAL if sign == 1 else RED
        ax.plot([end, end], [y-.26, y-.43], color=color, ls=':', lw=1.25)
        ax.plot([0, end], [y-.43]*2, color=color, lw=3, solid_capstyle='butt')
        ax.scatter([end], [y-.43], s=42, color=color, lw=0, zorder=4)
        ax.text(end+sign*.00044, y-.43, f'{end:.5f}', color=color, fontsize=11.5,
                ha='left' if sign == 1 else 'right', va='center', weight='bold',
                bbox=dict(facecolor='white', edgecolor='none', pad=1.8))
    label(.23, .188, 'Additional underestimate (percentage points)', 10.6, MUTED, align='center')

    # Same log axis for both sets, plus exact displayed values.
    label(.46, .662, 'Placement', 10, MUTED, True)
    label(.554, .662, 'Width (mm)', 10, MUTED, True)
    label(.748, .662, 'Log scale (ppm)', 10, MUTED, True, 'center')
    label(.888, .662, 'Per axis', 10.2, RED, True, 'right')
    label(.96, .662, 'Shared', 10.2, TEAL, True, 'right')
    low, height = .218, .421
    ax = fig.add_axes([.66, low, .158, height])
    ax.set_xscale('log')
    ax.set(xlim=(9, 2000), ylim=(-.5, 9.5), yticks=[])
    ax.set_xticks([10, 100, 1000], ['10', '100', '1,000'])
    ax.spines[:].set_visible(False)
    ax.tick_params(axis='x', which='both', length=0, labelsize=10, labelcolor=MUTED, pad=5)
    ax.grid(axis='x', color=pale, lw=.8)
    ax.set_facecolor('none')
    for i, r in enumerate(rows):
        y = 9-i
        pos = low+height*(y+.5)/10
        if i == first:
            fig.add_artist(Rectangle((.452, pos-height/20), .516, height/10,
                           transform=fig.transFigure, color='#ecf3f5', lw=0, zorder=-1))
        if not i or r['case'] != rows[i-1]['case']:
            label(.46, pos, r['case'].capitalize(), 10.7, bold=True)
            if i:
                rule(.46, .96, pos+height/20)
        width = r['width_mm']
        label(.554, pos, {'0.0': 'Point', '0.5': '0.500'}.get(width, width), 10.7, MUTED)
        ax.plot([separate[i], shared[i]], [y, y], lw=1.6, color='#9db1ba')
        for value, right, color, marker in [(separate[i], .888, RED, 'D'),
                                            (shared[i], .96, TEAL, 'o')]:
            ax.scatter(value, y, color=color, s=40, marker=marker, edgecolor='white',
                       lw=.8, zorder=3)
            label(right, pos, f'{value:,.2f}', 10.7, color, first == i, 'right')

    rule(.04, .96, .134)
    label(.04, .082, f'{min(separate):.2f} ppm per axis', 14, RED, True)
    label(.245, .082, 'or', 12, MUTED)
    label(.282, .082, f'{min(shared):.2f} ppm shared', 14, TEAL, True)
    label(.51, .082, 'keeps all ten estimates within 1% of the initial slowing.', 11.1)
    fig.savefig(destination, dpi=156, metadata={'Software': 'navier-stokes-vortex-lab'})
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
