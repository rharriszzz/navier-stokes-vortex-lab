"""R421. Count the remaining position conflicts at 0.8 µm per step."""
import argparse
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Polygon, Rectangle

from .plot_ring_flight import LINE
from .plot_ring_map import GOLD, INK, MUTED, RED, TEAL
from .plot_ring_remainder import read
from .ring_signs_regions import profile, slice_at

D = F(4, 5)
PANELS = (('hidden', 'difference', 'No offset signs', 'Starting height difference'),
          ('reported', 'difference', 'Both offset signs', 'Starting height difference'),
          ('reported', 'both', 'Both offset signs', 'Both starting heights'))
FILL = {0: '#dff2ed', 20: '#fceaca', 36: '#f8d4c6'}
COLOR = {0: TEAL, 20: GOLD, 36: RED}


def panel(rows, n):
    """Check the plotted cells and boundaries against the bound results."""
    mode, kept = PANELS[n][:2]
    data = {r['profile']: (int(r['hidden']), int(r['signed'])) for r in rows
            if r['gaps'] == '1' and r['kept'] == kept and r['shift_sign'] == r['lag_sign'] == mode}

    def count(r, v):
        return data[profile(D, r, v)][0]

    w = 1-D
    for r in (F(0), w/2, w, w*3/2, 2*w):
        for _, _, v in slice_at(D, r):
            result = 0
            if r*v:
                if n == 0 or min(r, v) > w:
                    result = 36
                elif r > w or n == 1 and r+v > w:
                    result = 20
            if data[profile(D, r, v)] != (result, 3 if result == 36 else 0):
                raise ValueError('unexpected region or endpoint')
    return count


def plot(folder: Path, destination: Path):
    rows = read(folder, 'results')
    fig = plt.figure(figsize=(14, 8.3))

    def text(x, y, s, size=12, color=INK, bold=False, ha='left'):
        fig.text(x, y, s, ha=ha, va='center', fontsize=size, color=color,
                 weight='bold' if bold else 'normal')

    text(.05, .937, 'Which measurements distinguish the drawings?', 23, bold=True)
    text(.05, .88, 'Possible position conflicts on ten maps at 0.8 µm per step. '
         'All panels keep the four movements and four reference gaps. Horizontal phase is hidden.', 11.7, MUTED)
    sample = F(3, 20)
    totals = []
    for n, (_, _, title, subtitle) in enumerate(PANELS):
        count = panel(rows, n)
        totals.append(count(sample, sample))
        left = .097 + .303*n
        width = .242
        text(left+width/2, .798, title, 15, bold=True, ha='center')
        text(left+width/2, .756, subtitle, 12.5, MUTED, ha='center')
        ax = fig.add_axes([left, .309, width, width*14/8.3])
        ax.set(xlim=(0, .4), ylim=(0, .4), aspect='equal')
        ax.spines[:].set_visible(False)
        ticks = [0, .1, .2, .3, .4]
        for setter in (ax.set_xticks, ax.set_yticks):
            setter(ticks, [f'{x:g}' for x in ticks])
        ax.tick_params(length=0, pad=7, labelsize=10.8, colors=MUTED)
        if n == 0:
            ax.set_ylabel('Phase difference bound ν (µm)', color=INK, fontsize=12, labelpad=9)
        ax.set_xlabel('Center shift bound ρ (µm)', color=INK, fontsize=12, labelpad=9)
        ax.set_facecolor(FILL[36 if n == 0 else 20])
        edges = dict(color=INK, lw=1.5, ls=(0, (3, 2)))
        if n:
            ax.add_patch(Rectangle((.2, .2), .2, .2, facecolor=FILL[36], lw=0))
            if n == 1:
                ax.add_patch(Polygon([(0, 0), (0, .2), (.2, 0)], fc=FILL[0], lw=0))
                ax.plot([0, .2], [.2, 0], **edges)
                ax.plot([.2, .2, .4], [.4, .2, .2], **edges)
            else:
                ax.add_patch(Rectangle((0, 0), .2, .4, facecolor=FILL[0], lw=0))
                ax.plot([.2, .2], [0, .4], **edges)
                ax.plot([.2, .4], [.2, .2], **edges)
        ax.plot([0, 0, .4], [.4, 0, 0], color=TEAL, lw=3.3, solid_capstyle='butt', clip_on=False)
        labels = (((20, 24),), ((6, 6), (10, 30), (30, 10), (30, 30)),
                  ((10, 24), (30, 10), (30, 30)))
        for i, j in labels[n]:
            value = count(F(i, 100), F(j, 100))
            ax.text(i/100, j/100, str(value), ha='center', va='center', weight='bold',
                    size=23, color=COLOR[value])
        ax.plot(float(sample), float(sample), marker='o', ms=11, mec='white', mew=1.6, color=INK)

    fig.add_artist(Line2D([.05, .95], [.183, .183], transform=fig.transFigure, color=LINE, lw=1))
    fig.add_artist(Line2D([.058], [.13], transform=fig.transFigure, marker='o', color=INK, ms=9))
    first, second, third = totals
    text(.075, .13, f'At 0.15 µm for both bounds, the count falls from {first} to {second} to {third}.', 12.7, bold=True)
    text(.05, .07, 'Dashed lines take the lower count. Either bound at zero rules out all conflicts. '
         'Only the regions marked 36 include the three matches in signed circulation.', 11.2, MUTED)
    fig.savefig(destination, dpi=128, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
