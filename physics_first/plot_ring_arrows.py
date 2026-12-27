"""Direction and size each resolve a different pair of tracing records."""
import argparse
from fractions import Fraction as F
from math import sqrt
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from .plot_ring_flight import LINE
from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_order import RUST
from .plot_ring_remainder import read

POSITIONS = ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1))


def illustration(row, p, d, x, z):
    i, j = int(row['start_'+p]), int(row['end_'+p])
    a, c = divmod(i, 5)
    b, e = divmod(j, 5)

    def reading(first, last):
        u, v = POSITIONS[first], POSITIONS[last]
        n, m = [((q-h+d/2)//d - (r-h+d/2)//d)
                for q, r, h in zip(v, u, (x, z), strict=True)]
        return round(float(d)*(n+sqrt(3)*m)/2, 1)

    return f'{i} → {j}', POSITIONS[a], POSITIONS[b], reading(a, b), reading(c, e)


def arrow(ax, start, end, color):
    ax.set(aspect='equal', xlim=(-1.4, 1.4), ylim=(-1.4, 1.4))
    ax.set_axis_off()
    ax.plot([-1.28, 1.28], [0, 0], color=LINE, lw=1.5)
    ax.plot([0, 0], [-1.28, 1.28], color=LINE, lw=1.5)
    for x, z in POSITIONS:
        ax.plot(x, z, 'o', ms=10, mfc='white', mec='#afbfcc', mew=1.5)
    ax.annotate('', xy=end, xytext=start, arrowprops=dict(arrowstyle='-|>', mutation_scale=22,
                shrinkA=6, shrinkB=6, color=color, lw=3.4), zorder=3)
    ax.plot(*start, 'o', ms=11.5, mfc='white', mec=color, mew=2.2, zorder=4)
    ax.plot(*end, 'o', ms=11.5, mfc=color, mec='white', mew=1.5, zorder=5)


def plot(folder: Path, destination: Path):
    rows = {int(r['number']): r for r in read(folder, 'examples')}
    fig = plt.figure(figsize=(14.8, 8.0))

    def text(x, y, s, size=12, color=INK, bold=False, ha='center'):
        fig.text(x, y, s, size=size, ha=ha, va='center', color=color,
                 weight='bold' if bold else 'normal')

    def rule(x, y, u, v):
        fig.add_artist(Line2D([x, u], [y, v], transform=fig.transFigure, lw=1, color=LINE))

    text(.04, .937, 'What do we lose if we keep only the direction of an arrow?', 21, bold=True, ha='left')
    text(.04, .875, 'Facing outline on one image. Each arm of the cross is 1 µm. '
         'The arrows show actual changes of drawing, before the coordinates are saved.', 12.1, MUTED, ha='left')
    text(.04, .803, 'Incompatible estimates', 12.2, RUST, True, 'left')
    text(.29, .803, 'Two accurate estimates', 12.2, TEAL, True, 'left')
    for x, fill, label in ((.59, 'white', 'Start'), (.712, INK, 'End')):
        fig.add_artist(Line2D([x], [.803], marker='o', mfc=fill, mec=INK, ms=8.4, mew=1.65,
                              transform=fig.transFigure))
        text(x+.015, .803, label, 11.5, ha='left')
    rule(.04, .756, .96, .756)
    rule(.5, .123, .5, .727)
    for n, center, title, ds, names in [
        (22246, .268, 'Wide · The horizontal directions differ', ('.54', '.23', '.31'),
         ('Down and left', 'Down and right')),
        (13285, .732, 'Narrow · Both arrows point up', ('1', '0', '0'),
         ('Up by 2 µm', 'Up by 1 µm'))]:
        r = rows[n]
        text(center, .701, title, 14.5, bold=True)
        results = [illustration(r, p, *map(F, ds)) for p in ('a', 'b')]
        a, b = results
        if a[4] != b[4] or (a[3] == b[3]) != bool(int(r['tenths'])) or not r['circulation_link']:
            raise ValueError('unexpected movement in illustration')
        for q, pos, color, name in zip(results, (center-.11, center+.11), (RUST, TEAL), names, strict=True):
            label, start, end, facing, far = q
            text(pos, .636, label, 13.5, color, True)
            arrow(fig.add_axes([pos-.089, .288, .178, .326]), start, end, color)
            text(pos, .258, name, 12.3, color, True)
            text(pos, .206, f'Display {facing:+.1f} µm'.replace('-', '−'), 12.5)
        text(center, .144, f'Image increment {float(ds[0]):g} µm     ·     '
             f'Both far displays {a[4]:+.1f} µm'.replace('-', '−'), 11.7, MUTED)
    rule(.04, .097, .96, .097)
    text(.04, .047, 'Both signed circulation changes can agree within their numerical ranges. '
         'Wide uses offsets 0.23 and 0.31 µm. Narrow uses zero offsets.', 11.7, MUTED, ha='left')
    fig.savefig(destination, dpi=128, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
