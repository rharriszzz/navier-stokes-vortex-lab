"""Where does the fixed vertical midpoint hide the Narrow example?"""
import argparse
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Polygon

from .plot_ring_flight import LINE
from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_order import RUST
from .plot_ring_remainder import read

GOLD = '#835613'
COLORS = ('#d4ece6', '#f7dda2', '#f4b49e')
EXAMPLES = (('A', F(7, 10), F(0), 'Both facing moves look small'),
            ('B', F(4, 5), F(1, 2), 'Both facing moves look large'),
            ('C', F(4, 5), F(3, 10), 'The far move is large in both'))


def phase_map(ax):
    # Strict comparison. Draw the closures of nonempty regions. The text
    # states the two tie conventions and the report gives each exact edge.
    f, t = 2/3, 3/4
    for color, points in [(0, [(.6, 0), (1, 0), (1, 1), (.6, .6)]),
                          (2, [(f, 0), (t, 0), (t, .125)]),
                          (2, [(f, f), (t, .625), (t, t)]),
                          (2, [(t, .375), (1, .5), (t, .625)]),
                          (1, [(t, .125), (1, .5), (t, .375)])]:
        ax.add_patch(Polygon(points, closed=True, fc=COLORS[color], ec='none'))
    ax.plot([.6, 1], [.6, 1], lw=1.3, color=MUTED, ls='--')
    for x in (f, t):
        ax.plot([x, x], [0, x], color=INK, lw=.9, ls=(0, (2, 3)))
    ax.set(xlim=(.6, 1), ylim=(0, 1), yticks=[0, .2, .4, .6, .8, 1])
    ax.set_xticks([.6, f, t, .85, 1], ['0.6', '⅔', '¾', '0.85', '1'])
    ax.tick_params(colors=MUTED, labelsize=11, pad=6, length=0)
    ax.set_xlabel('Spacing of saved marks (µm)', fontsize=12, color=INK, labelpad=10)
    ax.set_ylabel('Vertical offset (µm)', fontsize=12, color=INK, labelpad=10)
    ax.spines[['top', 'right']].set_visible(False)
    ax.spines[['left', 'bottom']].set_color(LINE)
    ax.text(.61, .915, 'Offsets repeat after one spacing.', fontsize=11, color=MUTED)
    for letter, d, z, _ in EXAMPLES:
        ax.plot(float(d), float(z), 'o', ms=19, mec='white', mfc=INK, mew=1.4, clip_on=False, zorder=4)
        ax.text(float(d), float(z), letter, ha='center', va='center', fontsize=10.5, color='white',
                fontweight='bold', zorder=5)


def plot(folder: Path, destination: Path):
    rows = {(F(r['delta']), F(r['z_phase']), r['layout']): r
            for r in read(folder, 'narrow') if r['rule']=='strict'}
    fig = plt.figure(figsize=(14.7, 8.3))

    def text(x, y, s, size=12, color=INK, bold=False, ha='left'):
        fig.text(x, y, s, size=size, ha=ha, va='center', color=color,
                 weight='bold' if bold else 'normal')

    def rule(y, x=.04, u=.96):
        fig.add_artist(Line2D([x, u], [y, y], transform=fig.transFigure, lw=1, color=LINE))

    text(.04, .94, 'When does a 2 µm move look like a 1 µm move?', 21, bold=True)
    text(.04, .876, 'Narrow map   ·   Both facing arrows point up. Both far arrows point down. '
         'A move counts as large only if its saved length exceeds 1.5 µm.', 12.2, MUTED)
    for x, color, label in [(.054, 0, 'One answer separates the pairs'),
                            (.379, 1, 'Separate answers needed'), (.666, 2, 'Both ways miss the difference')]:
        fig.add_artist(Line2D([x], [.801], marker='s', mfc=COLORS[color], mec='white', ms=15,
                              transform=fig.transFigure))
        text(x+.016, .801, label, 11.8, (TEAL, GOLD, RUST)[color], True)
    rule(.752)
    phase_map(fig.add_axes([.098, .209, .352, .497]))
    text(.507, .7, 'Saved vertical lengths (µm)', 14.5, bold=True)
    for x, name in [(.575, 'Spacing   /   offset'), (.775, 'Facing, 15 → 23'), (.875, 'Facing, 0 → 23'), (.95, 'Far, both')]:
        text(x if x < .6 else x-.018, .641, name, 10.1, MUTED, ha='center')
    for index, (letter, d, z, title) in enumerate(EXAMPLES):
        r, u = (rows[d, z, name] for name in ('either', 'separate'))
        if r['far_a'] != r['far_b'] or (r['matched'], u['matched']) != ('1', '1' if index < 2 else '0'):
            raise ValueError('Narrow example changed')
        y = .577-index*.161
        rule(y+.034, .507)
        text(.507, y-.009, letter, 12.8, bold=True)
        text(.594, y-.009, f'{float(d):g}   /   {float(z):g}', 12.2, ha='center')
        for x, k in [(.757, 'facing_a'), (.857, 'facing_b'), (.932, 'far_a')]:
            value = F(r[k])
            text(x, y-.009, f'{float(value):.1f}', 13.2, INK, value>F(3, 2), ha='center')
        text(.507, y-.075, title, 12.3, RUST if index < 2 else GOLD, True)
    text(.507, .141, 'Bold lengths exceed 1.5 µm. The two far readings always agree.', 10.7, MUTED)
    rule(.089)
    text(.04, .044, 'Grid ties go to the higher mark. Shading shows the open regions. '
         'The ¾ µm boundary depends on how a length of exactly 1.5 µm is treated.', 11.6, MUTED)
    fig.savefig(destination, dpi=128, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
