"""R431. Plot exact boundaries in the two signed Narrow examples."""
import argparse
from fractions import Fraction as F
from itertools import product
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_lag_report import PALETTE
from .plot_ring_remainder import read
from .ring_lag_edges import H, Interval, offsets
from .ring_lag_edges_inverse import Box, edge_partition
from .ring_lag_report_regions import minimum

COLORS = dict(PALETTE, impossible=('#475960', '#edf1f3'))
LINE = '#c0cfd6'


def evidence(folder, name):
    """Verify the projected rectangles against the archived complete order partitions."""
    row, = [r for r in read(folder, 'minimum') if r['report'] == name]
    key = tuple(F(row[k]) for k in ('a', 'b', 'nu')) + (
        row['direction'], F(row['ell']), F(row['eta']))
    tiles = [(rect, 'impossible' if m is None else minimum(m, {1425}))
             for rect, m in edge_partition(*key, {1425})]

    def axis(r, side):
        return Interval(F(r[side+'_lo']), F(r[side+'_hi']),
                        r[side+'_left'] == '1', r[side+'_right'] == '1')

    cells = [(Box(axis(r, 'minus'), axis(r, 'plus')), r['signed'] or 'impossible')
             for r in read(folder, 'edges') if r['grid'] == row['grid']]
    for box, cost in cells:
        for x, y in product(*[[t.lo]*t.left+[(t.lo+t.hi)/2]+[t.hi]*t.right for t in box]):
            found, = [v for rect, v in tiles if rect.admits(x, y)]
            if found != cost:
                raise ValueError('wrong signed tile', name, x, y)
    return key, tiles


def plot(folder: Path, destination: Path):
    (a, b, v, d, ell, eta), tiles = evidence(folder, 'B-four-counts')
    report, strips = evidence(folder, 'A-two-counts')
    if ((a, b, v, d, ell, eta) != (F('-.001'), F('.001'), F('.2'), 'unresolved', F('.35'), F('.25'))
            or report != (F('-.35'), F('-.25'), F('.25'), 'negative', F('-.175'), F('.0255'))):
        raise ValueError('wrong Narrow examples')
    first, second = offsets(v, H, H, d, ell, eta)
    if (first != (-v, -v, True, True) or second != (F('.1'), v, True, True)
            or [c for _, c in tiles] != ['impossible', '1', '0', '4']
            or [c for _, c in strips] != ['fail', '2', 'impossible']):
        raise ValueError('unexpected endpoints')
    fig = plt.figure(figsize=(13.5, 9.2))

    def text(x, y, label, size=12, color=INK, bold=False, ha='left'):
        fig.text(x, y, label, ha=ha, va='center', color=color, fontsize=size,
                 weight='bold' if bold else 'normal')

    def line(y):
        fig.add_artist(Line2D([.045, .955], [y, y], lw=1, color=LINE))

    text(.045, .955, 'NARROW    /    POSITIONS AND BOTH SIGNED CHANGES IN CIRCULATION', 10, TEAL, True)
    text(.045, .905, 'Moving one band edge can change how many counts suffice', 21, bold=True)
    text(.045, .857, 'Each region gives the fewest saved reference counts that rule out an identical record. '
         'All distances are in µm.', 12, MUTED)
    line(.82)
    text(.045, .776, 'Unresolved direction  ·  Example B', 15, bold=True)
    text(.045, .736, 'Reading +0.35   /   Error at most 0.25', 11.5)
    text(.045, .7, 'Offset bound 0.20   /   Shift from −0.001 to +0.001', 11.5)
    text(.045, .649, 'Possible true offsets before applying the direction', 11.5, bold=True)
    ax = fig.add_axes([.065, .548, .377, .093])
    ax.axis('off')
    ax.set(xlim=(-.23, .23), ylim=(-.7, .7))
    ax.plot([-.2, .2], [0, 0], color=LINE, lw=2)
    for x, lab in ((-.2, '−0.20'), (0, '0'), (.1, '+0.10'), (.2, '+0.20')):
        ax.plot([x, x], [-.08, .08], color=MUTED, lw=1)
        ax.text(x, -.37, lab, ha='center', va='center', fontsize=11, color=INK)
    ax.plot([float(second.lo), float(second.hi)], [0, 0], color=INK, lw=6, solid_capstyle='round')
    ax.plot([float(first.lo), float(second.lo), float(second.hi)], [0]*3, 'o', ms=8, color=INK)
    text(.045, .522, 'The wrap adds exactly one negative point.', 12, bold=True)
    text(.045, .479, 'It enters when the negative edge reaches 0.20.', 11.5)
    text(.045, .442, 'The positive piece enters at 0.10.', 11.5)
    text(.045, .373, 'With the positive edge held at 0.10', 12, bold=True)
    text(.045, .327, 'Negative edge 0.199', 11.5)
    text(.255, .327, '1 count suffices', 11.5, COLORS['1'][0], True)
    text(.045, .287, 'Negative edge 0.200', 11.5)
    text(.255, .287, '4 counts needed', 11.5, COLORS['4'][0], True)

    grid = fig.add_axes([.582, .344, .35, .442])
    grid.set(xlim=(0, .4), ylim=(0, .4), xticks=[0, .2, .4], yticks=[0, .1, .4])
    grid.set_xlabel('Distance to negative edge   τ₋', labelpad=8, fontsize=11.5, color=INK)
    grid.set_ylabel('Distance to positive edge   τ₊', labelpad=8, fontsize=11.5, color=INK)
    grid.tick_params(colors=MUTED, labelsize=10, length=4)
    for s in grid.spines.values():
        s.set_color(MUTED)
    labels = {'0': '0 counts', '1': '1 count', '4': '4 counts', 'impossible': 'Impossible'}
    for (x, y), name in tiles:
        color, fill = COLORS[name]
        if not (x.left and y.left and x.right == (x.hi == H) and y.right == (y.hi == H)):
            raise ValueError('unexpected side inclusion')
        grid.add_patch(Rectangle((float(x.lo), float(y.lo)), float(x.hi-x.lo), float(y.hi-y.lo),
                                 facecolor=fill, edgecolor='none'))
        grid.text(float((x.lo+x.hi)/2), float((y.lo+y.hi)/2), labels[name],
                  ha='center', va='center', color=color, weight='bold', fontsize=14)
    grid.axhline(float(second.lo), color=INK, lw=1.2)
    grid.axvline(float(-first.lo), color=INK, lw=1.2)
    grid.plot([.2], [.1], 'o', color=COLORS['4'][0], markeredgecolor='white', ms=9)
    text(.757, .251, 'Equality goes right and up. The dot requires 4 counts.', 10.5, MUTED, ha='center')
    line(.216)
    text(.045, .177, 'Negative direction  ·  Example A', 14, bold=True)
    text(.955, .177, 'Reading −0.175   /   Error at most 0.0255   /   Bound 0.25   /   Shift −0.35 to −0.25',
         10.8, ha='right')
    bar = fig.add_axes([.045, .092, .91, .054])
    bar.axis('off')
    bar.set(xlim=(0, .4), ylim=(0, 1))
    for (x, y), name in strips:
        if not x.left or x.right != (x.hi == H) or y != (0, H, True, True):
            raise ValueError('wrong negative strip')
        color, fill = COLORS[name]
        bar.axvspan(float(x.lo), float(x.hi), fc=fill)
        label = 'Even 4 can match' if name == 'fail' else '2 counts' if name == '2' else 'Impossible'
        bar.text(float((x.lo+x.hi)/2), .5, label, ha='center', va='center', fontsize=12,
                 weight='bold', color=color)
        if x.lo:
            bar.axvline(float(x.lo), color=INK, lw=1.2)
    text(.045, .049, 'Negative edge from 0 to 0.4', 11, bold=True)
    for x in (F('.15'), F('.2005')):
        text(.045+.91*float(x/H), .059, str(float(x)), 11, ha='center')
    text(.955, .049, 'Use the right region at equality. The positive edge has no effect.',
         10.5, MUTED, ha='right')
    fig.savefig(destination, dpi=128, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
