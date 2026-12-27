"""R422. The two reference lengths and all 25 ways of recording them."""
import argparse
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from .plot_ring_flight import LINE
from .plot_ring_map import GOLD, INK, MUTED, RED, TEAL
from .plot_ring_remainder import read
from .ring_gaps import MODES
from .ring_gaps_regions import profile

LABELS = ('None', 'Lower', 'Upper', 'Equal?', 'Both')
STYLE = {0: ('#d5eee7', TEAL), 3: ('#fff0d8', GOLD), 16: ('#fff0d8', GOLD),
         20: ('#fee2c4', '#924515'), 36: ('#f9d1c5', RED)}


def cells(folder):
    """Read the proof for the specified point and the complete protected range."""
    code = profile(F(4, 5), F(1, 5), F(2, 5))
    point = {(r['facing'], r['far']): r for r in read(folder, 'results')
             if r['shift_sign'] == 'reported' and r['profile'] == code}
    choices = {(r['facing'], r['far']): r for r in read(folder, 'choices')
               if r['shift_sign'] == 'reported'}
    if len(point) != 25 or point.keys() != choices.keys():
        raise ValueError('incomplete choices')
    for key, row in choices.items():
        if any(point[key][k] != row[k] for k in ('geometries', 'hidden', 'signed')):
            raise ValueError('inconsistent counts')
        if (row['minimum_hidden'] == '1') != (key == ('lower', 'upper')):
            raise ValueError('minimum for positions')
        if (row['minimum_signed'] == '1') != (key == ('lower', 'none')):
            raise ValueError('minimum with circulation')
    return choices


def markers(ax):
    """The continuous reference lengths, before counting image steps."""
    ax.set(xlim=(0, 2), ylim=(-1.38, 1.5))
    ax.axis('off')
    for x, side, choice in ((.48, 'Facing', -1), (1.52, 'Far', 1)):
        ax.text(x, 1.39, side, color=INK, ha='center', va='center', size=13, weight='bold')
        for step, name in ((-1, 'Lower'), (1, 'Upper')):
            selected = step == choice
            ax.plot([x, x], [0, step], color=TEAL if selected else LINE, lw=5 if selected else 2,
                    solid_capstyle='butt')
            ax.text(x, .5*step, name, color=TEAL if selected else MUTED, ha='center', va='center',
                    size=12, weight='bold' if selected else 'normal',
                    bbox=dict(fc='white', ec='none', pad=3))
            ax.plot([x-.16, x+.16], [step, step], lw=2.5, color=TEAL if selected else LINE)
        ax.plot(x, 0, 'o', ms=10, mec='white', mew=1.5, color=INK)
    ax.text(1, 0, 'Center', color=INK, size=11.5, ha='center', va='center')
    ax.text(1, -1.31, 'Each gap is 1 µm long.', color=MUTED, size=11.5, ha='center', va='center')


def matrix(ax, values, field):
    ax.axis('off')
    ax.set(xlim=(-1.36, 5), ylim=(5, -1.55))
    ax.text(2.5, -1.16, 'Far reading', color=MUTED, size=12, ha='center', va='center')
    ax.text(-.14, -.38, 'Facing', color=MUTED, size=11.5, ha='right', va='center')
    for i, name in enumerate(LABELS):
        ax.text(i+.5, -.38, name, color=INK, size=11.3, ha='center', va='center')
        ax.text(-.14, i+.5, name, color=INK, size=11.3, ha='right', va='center')
    for i, f in enumerate(MODES):
        for j, b in enumerate(MODES):
            row = values[f, b]
            n = int(row[field])
            winner = row['minimum_'+field] == '1'
            fill, color = STYLE[n]
            ax.add_patch(Rectangle((j+.035, i+.035), .93, .93, fc=fill,
                                   ec=TEAL if winner else 'none', lw=2.5))
            ax.text(j+.5, i+.5, str(n), ha='center', va='center', size=16, color=color, weight='bold')


def plot(folder: Path, destination: Path):
    values = cells(folder)
    fig = plt.figure(figsize=(15, 8.2))

    def text(x, y, s, size=12, color=INK, bold=False, ha='left'):
        fig.text(x, y, s, ha=ha, va='center', fontsize=size, color=color,
                 weight='bold' if bold else 'normal')

    text(.045, .935, 'Which reference gaps should we save?', 24, bold=True)
    text(.045, .875, 'Possible conflicts on ten maps at 0.8 µm per step. Record both starting heights, '
         'four signed movements and which way the centers shifted.', 12.3, MUTED)
    text(.045, .831, 'Allow 0.2 µm for the common shift and half a step for the difference in local alignment. '
         'Horizontal alignment is unknown.', 12.3, MUTED)
    fig.add_artist(Line2D([.045, .955], [.786, .786], transform=fig.transFigure, color=LINE, lw=1))
    for x, title in ((.147, 'Reference marks'), (.45, 'Positions alone'), (.798, 'With signed circulation')):
        text(x, .731, title, 15.5, bold=True, ha='center')
    markers(fig.add_axes([.035, .241, .224, .407]))
    matrix(fig.add_axes([.27, .219, .33, .465]), values, 'hidden')
    matrix(fig.add_axes([.618, .219, .33, .465]), values, 'signed')
    text(.147, .171, 'Count steps in each gap.', 11.7, TEAL, True, 'center')
    text(.45, .171, 'Save both highlighted counts.', 11.7, TEAL, True, 'center')
    text(.798, .171, 'Save the lower count on the facing side.', 11.7, TEAL, True, 'center')
    fig.add_artist(Line2D([.045, .955], [.12, .12], transform=fig.transFigure, color=LINE, lw=1))
    text(.045, .064, 'A box marks the fewest answers that leave zero conflicts. “Equal?” saves one yes or no '
         'answer. “Both” saves two ordered counts.', 12, MUTED)
    fig.savefig(destination, dpi=128, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
