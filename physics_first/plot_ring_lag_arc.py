"""R426. Largest circular error radius still separating three signed comparisons."""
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
from .ring_lag_arc import H, onset
from .ring_lag_arc_regions import limits

E, W, C = F('.001'), F('.2'), F('.3')
GREEN, AMBER, GRAY = '#bfe7dd', '#ffe1ad', '#edf1f4'
OCHRE = '#914700'


def curves(folder):
    """Use exact knots, checked by both decision paths and every relevant table row."""
    row, = [r for r in read(folder, 'geometry') if r['signed_orders']]
    if row['geometry'] != '1425' or row['signed_orders'] != '13285 16435 19375':
        raise ValueError('signed inventory')
    pair = tuple(map(int, row['drawings'].split()))
    rows = [r for r in read(folder, 'onsets') if r['geometry'] == '1425']

    def get(a, b, key, x):
        ref = limits(1425, pair, a, b, x, key)
        if (ref.union, ref.arc) != tuple(onset(pair, a, b, x, key, m) for m in ('union', 'arc')):
            raise ValueError('radius check')
        return ref

    checked = 0
    for r in rows:
        a, b, x = (F(r[k]) for k in ('a', 'b', 'ell'))
        if (a, b) not in ((-E, E), (-C, -C)) or r['choice'] not in ('two', 'all'):
            continue
        info = get(a, b, r['choice'], x)
        for name, t in zip(('union', 'arc'), info[1:], strict=True):
            values = (str(t.radius), str(int(t.attained))) if t else ('', '')
            if values != (r[name+'_infimum'], r[name+'_attained']):
                raise ValueError('archived threshold')
        checked += 1
    if checked != 44:
        raise ValueError('example coverage', checked)

    def curve(a, b, xs):
        def point(x):
            # The right-hand endpoint of the lower graph is the limit at +h.
            lag = -H if x == H else x
            t = get(a, b, 'all', lag)
            if a == -E and t != get(a, b, 'two', lag):
                raise ValueError('two and four disagree')
            if t.exact or not t.arc or (a == -C) != (t.union is None):
                raise ValueError('wrong interval')
            return t.arc.radius, t.union.radius if t.union else H

        points = [point(x) for x in xs]
        for (x, y), (p, q) in zip(pairwise(xs), pairwise(points), strict=True):
            if point((x+y)/2) != tuple((v+w)/2 for v, w in zip(p, q, strict=True)):
                raise ValueError('missing corner')
        return [list(map(float, z)) for z in (xs, *zip(*points, strict=True))]

    positive = (W/2, C/2, W, C, H)
    return (curve(-E, E, (-W, -W/2, F(0), W/2, W)),
            curve(-E, E, (W+E, C, H-E)),
            curve(-C, -C, (*(-v for v in reversed(positive)), F(0), *positive)))


def number(t):
    return f'{t:.3f}'.replace('-', '−') if t else '0'


def graph(ax, data, ticks, top, y_axis=True, seam=False):
    x, y, shared = data
    ax.set(xlim=(x[0], x[-1]), ylim=(0, top), facecolor=GRAY)
    ax.set_xticks(ticks, [number(t) for t in ticks])
    levels = [.05*i for i in range(5 if top == .22 else 4)]
    ax.set_yticks(levels, [f'{t:.2f}' if t else '0' for t in levels] if y_axis else [])
    ax.tick_params(length=0, pad=8, colors=MUTED, labelsize=11)
    if y_axis:
        ax.set_ylabel('Radius η (µm)', labelpad=11, color=INK, fontsize=12, weight='bold')
    for side in ax.spines.values():
        side.set_visible(False)
    ax.fill_between(x, y, shared, color=AMBER, lw=0)
    ax.fill_between(x, 0, y, color=GREEN, lw=0)
    ax.grid(color='white', lw=1.0)
    if y != shared and not seam:
        ax.plot(x[1:-1], shared[1:-1], color=OCHRE, lw=2.1, ls=(0, (4, 3)))
    ax.plot(x, y, color=TEAL, lw=2.8, zorder=4, solid_capstyle='round')
    ax.plot(x, y, linestyle='none', marker='o', ms=7, mec='white', mew=.9,
            mfc=TEAL, clip_on=False, zorder=5)
    if seam:
        ax.plot(x[-1], y[-1], 'o', ms=7, mec=TEAL, mew=2, mfc='white', zorder=6, clip_on=False)


def plot(folder: Path, destination: Path):
    near, upper, whole = curves(folder)
    fig = plt.figure(figsize=(15.2, 10), facecolor='white')

    def label(x, y, text, size=12, color=MUTED, bold=False, align='left'):
        fig.text(x, y, text, size=size, color=color, weight='bold' if bold else 'regular',
                 ha=align, va='center')

    label(.046, .950, 'How much error can the offset reading tolerate?', 24, INK, True)
    label(.046, .899, 'Three Narrow comparisons with signed circulation changes    ·    '
          '0.8 µm grid    ·    The solid line is the largest radius that still separates them.', 13)
    for x, fill, text in ((.047, GREEN, 'Separate on or below the line'),
                          (.360, AMBER, 'Match only with two different offsets'),
                          (.718, GRAY, 'Match with a common offset')):
        fig.add_artist(Rectangle((x, .837), .023, .025, fc=fill, ec='none'))
        label(x+.032, .849, text, 12.2, INK, True)
    for y in (.809, .415):
        fig.add_artist(Line2D([.046, .953], [y, y], color=LINE, lw=1.1))
    label(.046, .772, 'A    Center shift s from −0.001 to +0.001 µm', 16, INK, True)
    label(.953, .772, 'Two counts or all four', 13.2, INK, True, 'right')
    a = fig.add_axes([.112, .525, .505, .213])
    b = fig.add_axes([.700, .525, .246, .213])
    graph(a, near, near[0], .22)
    graph(b, upper, upper[0], .22, y_axis=False)
    a.text(0, .082, 'Crossing zero\nallows a match', ha='center', va='center',
           color=OCHRE, weight='bold', size=11.9)
    a.text(-.191, .180, 'Above the dashed line,\na common offset works', color=MUTED,
           size=11.4, va='center')
    b.text(.300, .137, '0.099 µm at +0.300', ha='center', color=TEAL, weight='bold', size=11.9)
    b.plot([.30, .30], [.103, .126], color=TEAL, lw=1.2)
    label(.112, .447, 'At every offset outside the two panels, all three comparisons match even at zero radius.', 12.1)
    label(.046, .374, 'B    Center shift s fixed at −0.300 µm', 16, INK, True)
    label(.953, .374, 'All four counts', 13.2, INK, True, 'right')
    c = fig.add_axes([.112, .157, .834, .182])
    graph(c, whole, [i/10 for i in range(-4, 5)], .17, seam=True)
    c.text(0, .125, 'No common offset gives a match anywhere on the circle', ha='center', va='center',
           size=12.5, weight='bold', color=OCHRE)
    label(.529, .087, 'Measured offset ℓ in µm, far minus facing', 13.2, INK, True, 'center')
    label(.046, .038, 'At +0.400 use −0.400. The closed error range can extend to radius 0.400 µm. '
          'These ideal limits give no experimental accuracy.', 11.9)
    fig.savefig(destination, dpi=128, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
