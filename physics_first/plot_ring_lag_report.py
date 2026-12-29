"""R430. Least saved reference counts for two unresolved Narrow reports."""
import argparse
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_remainder import read
from .ring_lag_report import COUNTS, Interval, bands, merge

SETTINGS = (('-.35', '-.25', '.25'), ('-.001', '.001', '.2'))
T, R = F('.05'), F('.025')
BLUE, PURPLE = '#164e87', '#553aaa'
LINE = '#c9d7de'
PALETTE = {'0': (TEAL, '#daf3eb'), '1': (BLUE, '#ddebfc'), '2': (PURPLE, '#e6e3fa'),
           '4': ('#80420b', '#ffebce'), 'fail': ('#8e2740', '#fae1e6')}
LABEL = {'0': '0 counts', '1': '1 count', '2': '2 counts', '4': '4 counts', 'fail': 'Even 4 can match'}


def evidence(folder):
    """Read the saved intervals. Verify all four choices against the mark calculation."""
    link, = [r for r in read(folder, 'geometry') if r['signed_orders']]
    if link['geometry'] != '1425' or link['signed_orders'] != '13285 16435 19375':
        raise ValueError('Narrow geometry')
    pair = tuple(map(int, link['drawings'].split()))
    data = read(folder, 'ranges')
    for setting in SETTINGS:
        a, b, v = map(F, setting)
        pieces = []
        choices = {k: [] for k in COUNTS}
        for row in data:
            if (row['direction'] != 'unresolved' or row['feasible'] != '1'
                    or tuple(F(row[k]) for k in ('a', 'b', 'nu', 'tau', 'eta')) != (a, b, v, T, R)):
                continue
            s = Interval(F(row['lo']), F(row['hi']), row['left'] == '1', row['right'] == '1')
            cost = 'fail'
            for k in COUNTS:
                if '1425' in row[k].split():
                    choices[k].append(s)
                elif cost == 'fail':
                    cost = str(len(COUNTS[k]))
            if cost != row['signed']:
                raise ValueError('least counts')
            if pieces and pieces[-1][1] == cost:
                s, = merge([pieces.pop()[0], s])
            pieces.append((s, cost))
        for k in COUNTS:
            if merge(choices[k]) != bands(pair, a, b, v, T, 'unresolved', R, k):
                raise ValueError('reading set', k)
        if merge(t for t, _ in pieces) != (Interval(-T-R, T+R, True, True),):
            raise ValueError('calibration limits')
        yield pieces


def plot(folder, destination):
    first, second = evidence(folder)
    fig = plt.figure(figsize=(13, 8.3))
    fig.subplots_adjust(0, 0, 1, 1)

    def text(x, y, s, size, color=INK, weight='normal', align='left'):
        fig.text(x, y, s, fontsize=size, color=color, fontweight=weight, ha=align, va='center')

    def rule(y):
        fig.add_artist(Line2D([.042, .958], [y, y], color=LINE, lw=1, transform=fig.transFigure))

    text(.042, .947, 'Which saved counts rule out a match?', 24, weight='bold')
    text(.042, .891, 'Three Narrow comparisons with both signed changes in circulation', 14, MUTED)
    text(.958, .948, 'MODEL   /   0.8 µm GRID', 10.5, TEAL, 'bold', 'right')
    rule(.849)
    text(.042, .799, 'Minimum counts for an unresolved direction', 15.5, weight='bold')
    text(.958, .799, 'Band ±0.05 µm    ·    Error ≤ 0.025 µm', 12, MUTED, align='right')
    left, width = .28, .666
    for y, label, setting, pieces in (
            (.700, 'A', 's from −0.35 to −0.25 µm', first),
            (.587, 'B', 's from −0.001 to 0.001 µm', second)):
        text(.042, y+.017, label, 16, TEAL, 'bold')
        text(.077, y+.017, setting, 11.6, weight='bold')
        text(.077, y-.019, '|λ| ≤ '+('0.25' if label == 'A' else '0.20')+' µm', 11.5, MUTED)
        ax = fig.add_axes([left, y-.039, width, .078])
        ax.set(xlim=(-.075, .075), ylim=(0, 1))
        ax.set_axis_off()
        for s, cost in pieces:
            x, z = float(s.lo), float(s.hi)
            ink, fill = PALETTE[cost]
            ax.add_patch(Rectangle((x, 0), z-x, 1, color=ink if cost == '2' else fill, lw=0))
            if cost == '2':
                if (s.lo, s.hi, s.left, s.right) != (R, F('.026'), True, False):
                    raise ValueError('detail window')
                continue
            ax.text((x+z)/2, .5, LABEL[cost], color=ink, ha='center', va='center',
                    fontsize=13, weight='bold')
    for i, tick in enumerate(('−0.075', '−0.025', '+0.025', '+0.075')):
        text(left+width*i/3, .518, tick, 11.7, MUTED, align='center')
    text(.042, .518, 'Reading ℓ in µm', 11.7, MUTED)
    text(.042, .46, 'At −0.025 use the left segment. At +0.025 use the right segment, starting with the thin purple strip in B.', 12)
    rule(.416)

    text(.042, .368, 'B up close', 15.5, weight='bold')
    text(.188, .368, 'At +0.025 two counts suffice. At +0.026 the lower facing count alone suffices.', 12.5)
    ax = fig.add_axes([left, .16, width, .173])
    ax.set(xlim=(.024, .027), ylim=(-.38, 2.38))
    ax.set_axis_off()
    for k in (25, 26):
        ax.axvline(k/1000, lw=1.2, ls=(0, (3, 3)), color=LINE)
    levels = {'fail': 2, '2': 1, '1': 0}
    for s, cost in second:
        if cost not in levels:
            continue
        ink, _ = PALETTE[cost]
        y = levels[cost]
        text(.042, .16+.173*(y+.38)/2.76, LABEL[cost], 12.3, ink, 'bold')
        ax.plot([float(s.lo), float(s.hi)], [y, y], lw=5.2, color=ink, solid_capstyle='butt')
        for x, closed in ((s.lo, s.left), (s.hi, s.right)):
            if F('.024') < x < F('.027'):
                ax.plot(float(x), y, 'o', ms=10, mfc=ink if closed else 'white', mec=ink, mew=2.1)
    for i in range(4):
        text(left+width*i/3, .134, f'+0.0{24+i}', 11.7, MUTED, align='center')
    text(.042, .134, 'Reading ℓ in µm', 11.7, MUTED)
    rule(.097)
    text(.042, .052, 'Filled ends include the reading. Open ends exclude it. The two counts are lower facing and upper far.', 11.8, MUTED)
    fig.savefig(destination, dpi=128, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
