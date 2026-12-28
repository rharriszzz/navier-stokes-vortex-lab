"""R427. The exact offset, its sign, a finite reading and the bound alone."""
import argparse
from fractions import Fraction as F
from itertools import pairwise
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from .plot_ring_flight import LINE
from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_remainder import read
from .ring_lag_plan import COUNTS, H, MODES, plans
from .ring_lag_plan_regions import W, bound_cuts, limits

A, B = F('-.35'), F('-.25')
GREEN, AMBER = '#c7eae2', '#ffdfab'
OCHRE, BLUE = '#8e4600', '#2b6396'


def limits_and_examples(folder):
    """Find the end of each separating region and check the illustrated contrasts."""
    data = {int(r['geometry']): r for r in read(folder, 'geometry')}
    if data[1425]['signed_orders'] != '13285 16435 19375':
        raise ValueError('signed inventory')
    pair = tuple(map(int, data[1425]['drawings'].split()))

    def costs(v, eta):
        direct = plans(pair, A, B, v)
        decisions = [limits(1425, A, B, v, k).decisions(eta) for k in COUNTS]
        if decisions != [direct[k].decisions(eta) for k in COUNTS]:
            raise ValueError('direct decisions')
        return tuple(next((str(len(COUNTS[k])) for k, yes in zip(COUNTS, column, strict=True)
                           if not yes), 'fail') for column in zip(*decisions, strict=True))

    for r in read(folder, 'minimum'):
        if r['comparison'] == 'combined' and (F(r['a']), F(r['b'])) == (A, B):
            if costs(F(r['nu']), F(r['eta'])) != tuple(r[m] for m in MODES):
                raise ValueError('minimum')
    if costs(0, H) != ('0',)*4:
        raise ValueError('zero')
    ends = dict.fromkeys(MODES, F(0))
    for x, y in pairwise(bound_cuts(A, B)):
        values = costs(y, H)
        if values != costs((x+y)/2, F(1, 10**18)):
            raise ValueError('missing cut')
        for m, answer in zip(MODES, values, strict=True):
            if answer == '4' and ends[m] == x:
                ends[m] = y
            elif answer != 'fail':
                raise ValueError('unexpected cost')
    if ends != dict(value=-B, sign=W, reading=0, hidden=0):
        raise ValueError('wrong limits')

    example, = [r for r in read(folder, 'worked') if r['report'] == 'outer']
    x, y, ell, eta = (F(example[k]) for k in ('lag_a', 'lag_b', 'ell', 'eta'))
    if (x, y, ell, eta) != (F('.0005'), F('-.0005'), 0, F('.001')):
        raise ValueError('worked lags')

    t = plans(tuple(map(int, data[22]['drawings'].split())), -A, -A, W)['none'].onset
    grouped = {}
    for r in read(folder, 'examples'):
        if (r['report'].startswith('facing-') and r['mode'] == 'reading'
                and r['choice'] == 'none' and F(r['nu']) == W):
            right = t.admits(F(r['eta']))
            counts = int(r['hidden']), int(r['hidden_disjoint'])
            if counts != grouped.setdefault(right, counts):
                raise ValueError('count change')
    if t != (F('.075'), False) or grouped != {False: (46, 30), True: (56, 30)}:
        raise ValueError('wrong step')
    return ends, (x, y, ell, eta), (t.radius, *grouped[False], grouped[True][0])


def axis(ax, start, stop, ticks):
    ax.set_xlim(start, stop)
    ax.set_xticks(ticks, [f'{t:g}'.replace('-', '−') for t in ticks])
    ax.tick_params(length=0, labelsize=11.5, pad=8, colors=MUTED)
    ax.set_yticks([])
    ax.spines[:].set_visible(False)


def intervals(ax, ends):
    axis(ax, 0, .4, [0, .1, .2, .25, .3, .4])
    ax.set_ylim(-.52, 3.52)
    for t in ax.get_xticks():
        ax.axvline(t, color=LINE, lw=1.1, clip_on=False)
    for y, (m, label) in enumerate((('hidden', 'Bound alone'),
                                    ('reading', 'Any error radius η > 0'),
                                    ('sign', 'Exact sign only'), ('value', 'Exact offset'))):
        ax.text(-.012, y, label, va='center', ha='right', fontsize=12.8, weight='bold', color=INK)
        limit = float(ends[m])
        if limit:
            ax.add_patch(Rectangle((0, y-.36), limit, .72, fc=GREEN, ec='none', zorder=3))
            ax.text(limit/2, y, 'Four counts separate', va='center', ha='center',
                    color=TEAL, fontsize=12.7, weight='bold', zorder=4)
            ax.plot(limit, y, 'o', ms=10, mfc=TEAL, mec='white', mew=1.5, zorder=5)
        ax.add_patch(Rectangle((limit, y-.36), .4-limit, .72, fc=AMBER, ec='none', zorder=3))
        ax.text(.2+limit/2, y, 'A match remains', va='center', ha='center', weight='bold',
                color=OCHRE, size=12.7, zorder=4)
        ax.plot(0, y, 'o', ms=8, mfc=INK, mec='white', mew=1.3, clip_on=False, zorder=5)


def shared(ax, example):
    x, y, ell, eta = map(float, example)
    axis(ax, -.00156, .00156, [-.0015, -.0005, 0, .0005, .0015])
    ax.set_ylim(-.45, 1.54)
    ax.axvspan(x-eta, y+eta, color=GREEN, lw=0, zorder=0)
    ax.axvline(ell, color=TEAL, ls=(0, (3, 2)), lw=1.6)
    for value, level, color, label in ((x, 1, BLUE, 'True +0.0005'), (y, 0, OCHRE, 'True −0.0005')):
        ax.plot([value-eta, value+eta], [level]*2, lw=3.3, color=color, marker='|', mew=2.2, ms=15)
        ax.plot(value, level, 'o', mfc=color, mec='white', mew=1.4, ms=11, zorder=5)
        ax.plot(ell, level, 'o', mfc='white', mec=TEAL, mew=2.2, ms=9, zorder=5)
        left = value < 0
        ax.text(value + (-.00006 if left else .00006), level+.19, label,
                fontsize=11.7, color=color, weight='bold', ha='right' if left else 'left')


def jump(ax, step):
    radius, low, disjoint, high = step
    t = float(radius)
    axis(ax, 0, .4, [0, t, .2, .3, .4])
    ax.set_ylim(24, 63)
    ax.set_yticks([disjoint, low, high])
    for y in (disjoint, low, high):
        ax.axhline(y, color=LINE, lw=1.2, zorder=0)
    ax.axvline(t, color=MUTED, ls=(0, (3, 3)), lw=1.2)
    for i, j, y in ((0, t, low), (t, .4, high)):
        ax.plot([i, j], [y, y], color=BLUE, lw=3.3, solid_capstyle='round')
    ax.plot(t, low, 'o', ms=10, mfc=BLUE, mec='white', mew=1.3)
    ax.plot(t, high, 'o', ms=9, mfc='white', mec=BLUE, mew=2.1)
    ax.plot([0, .4], [disjoint]*2, color=TEAL, lw=3.3, solid_capstyle='round')
    ax.text(.39, high-5.7, 'Matching comparisons', color=BLUE, weight='bold', size=12, ha='right')
    ax.text(.39, disjoint+3.1, 'Maximum disjoint', color=TEAL, weight='bold', size=12, ha='right')


def plot(folder: Path, destination: Path):
    ends, example, step = limits_and_examples(folder)
    fig = plt.figure(figsize=(15.2, 10.2), facecolor='white')

    def label(x, y, text, size=12, color=MUTED, bold=False, align='left'):
        fig.text(x, y, text, size=size, color=color, ha=align, va='center',
                 weight='bold' if bold else 'regular')

    label(.045, .948, 'Which counts will work before the offset is read?', 24, INK, True)
    label(.045, .898, 'Choose once for all possible readings on a 0.8 µm grid.   '
          'In panel A, a match means that even all four counts can agree.', 12.7)
    for y in (.862, .452, .093):
        fig.add_artist(Line2D([.045, .955], [y, y], lw=1.2, color=LINE))
    label(.045, .821, 'A    Three Narrow comparisons with signed circulation changes', 16, INK, True)
    label(.955, .821, '−0.35 ≤ s ≤ −0.25 µm', 13.5, INK, True, 'right')
    intervals(fig.add_axes([.253, .595, .686, .191]), ends)
    label(.596, .531, 'Independent bound ν on the true offset magnitude (µm)', 12.4, INK, True, 'center')
    label(.045, .486, 'At ν = 0, no counts are needed. The green dots include ν = 0.25 for the exact offset and ν = 0.20 for its sign.', 12.1)
    fig.add_artist(Line2D([.5, .5], [.118, .424], lw=1.2, color=LINE))
    label(.045, .409, 'B    Both offsets can report zero', 15.8, INK, True)
    label(.045, .366, 'Same three comparisons   ·   ν = 0.25 µm   ·   η = 0.001 µm', 11.9)
    shared(fig.add_axes([.074, .223, .385, .116]), example)
    label(.2665, .161, 'Possible readings ℓ (µm)', 12.3, INK, True, 'center')
    label(.045, .121, 'The shaded range of shared readings includes zero.', 11.8)
    label(.529, .409, 'C    Ten more matches above 0.075 µm', 15.8, INK, True)
    label(.529, .366, 'Positions only   ·   Hidden alignment   ·   No counts saved', 11.9)
    jump(fig.add_axes([.572, .223, .367, .116]), step)
    label(.7555, .161, 'Error radius η (µm)', 12.3, INK, True, 'center')
    label(.529, .121, 'All ten maps with s = 0.35 µm and ν = 0.20 µm', 11.8)
    label(.045, .049, 'Both starting heights and all four signed movements are saved throughout. '
          'These are model limits. Experimental precision remains open.', 12)
    fig.savefig(destination, dpi=128, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
