"""R423. Compare six reported intervals of the same width and the exact shift limit."""
import argparse
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from .plot_ring_flight import LINE
from .plot_ring_map import GOLD, INK, MUTED, RED, TEAL
from .plot_ring_remainder import read
from .ring_intervals_regions import RULES, holds, profile

D = F(4, 5)
E = F(1, 1000)
W = 1-D
FIELDS = ('hidden', 'signed')
PANELS = (('Around zero', ('touch-left', 'cross-zero', 'touch-right'), 0),
          ('Around +0.2 µm', ('cross-right', 'touch-w', 'above-w'), W))


def examples(folder):
    """Verify the displayed counts from geometry weights and the full endpoint conditions."""
    rows = {r['report']: r for r in read(folder, 'examples') if r['choice'] == 'all'
            and F(r['delta']) == D and F(r['lag']) == E}
    groups = {int(r['geometry']): (int(r['orders']), len(r['signed_orders'].split()))
              for r in read(folder, 'geometry')}
    values = {}
    for name, r in rows.items():
        a, b = F(r['a']), F(r['b'])
        flags = profile(D, a, b, E)
        mask = [n for n in groups if holds(RULES[n, 'all'], flags)]
        totals = tuple(sum(groups[n][j] for n in mask) for j in (0, 1))
        if totals != tuple(int(r[k]) for k in FIELDS):
            raise ValueError('unexpected count', name)
        values[name] = a, b, totals
    for _, names, _ in PANELS:
        if any(values[n][1]-values[n][0] != 2*E for n in names):
            raise ValueError('unequal widths')
    return values


def shade(values):
    return RED if values[1] else GOLD if values[0] else TEAL


def decimal(t, digits=3):
    return f'{float(t):.{digits}f}'.replace('-', '−') if t else '0'


def panel(ax, title, names, origin, values):
    ax.axis('off')
    ax.set(xlim=(0, 1), ylim=(-.8, 4.8))

    def label(x, y, s, size=12, color=INK, bold=False, ha='center'):
        ax.text(x, y, s, fontsize=size, color=color, weight='bold' if bold else 'regular',
                ha=ha, va='center')

    label(0, 4.39, title, 15.5, bold=True, ha='left')
    label(0, 3.49, 'Reported shift s  (µm)', 11.6, MUTED, ha='left')
    label(.695, 3.49, 'Positions', 11.6, MUTED)
    label(.89, 3.49, '+ circulation', 11.6, MUTED)
    start = min(values[n][0] for n in names)

    def x(t):
        return .051+.124*float((t-start)/E)

    for t in (start+j*E for j in range(5)):
        important = t == origin
        ax.plot([x(t)]*2, [-.12, 3.03], color=MUTED if important else LINE, lw=1.25 if important else .8,
                ls=(0, (3, 3)) if important else 'solid', zorder=0)
        label(x(t), -.52, decimal(t), 11.4, INK if important else MUTED, important)
    for y, name in zip((2.53, 1.50, .47), names, strict=True):
        a, b, totals = values[name]
        color = shade(totals)
        ax.plot([x(a), x(b)], [y, y], lw=4, color=color, marker='o', ms=8)
        for u, n in zip((.695, .89), totals, strict=True):
            ax.add_patch(Rectangle((u-.081, y-.368), .162, .736,
                                   fc='#e1f2ed' if n == 0 else '#fcf0dd' if not totals[1] else '#fbe3dc'))
            label(u, y, str(n), 15, TEAL if n == 0 else color, True)


def exact(ax, values):
    ax.axis('off')
    ax.set(xlim=(-.44, .44), ylim=(-.4, 1.4))
    names = ('negative-half', 'exact-left', 'exact-zero', 'exact-right', 'positive-half')
    points = [values[name] for name in names]
    if any(a != b or any(totals) for a, b, totals in points):
        raise ValueError('shift contacts')
    for left, right, name in ((-D/2, -W, 'exact-above'), (-W, W, 'exact-zero'),
                              (W, D/2, 'exact-below')):
        a, b, totals = values[name]
        if a != b or a != (left+right)/2:
            raise ValueError('shift within band')
        color = shade(totals)
        ax.plot([float(left), float(right)], [.42]*2, color=color, lw=6, solid_capstyle='butt')
        ax.text(float(a), 1.04, f'{totals[0]} pairs   /   {totals[1]} with circulation',
                color=color, size=12.6, weight='bold', ha='center', va='center')
    for t, _, _ in points:
        if t:
            ax.plot(float(t), .42, marker='o', ms=11, mfc='white', mec=TEAL, mew=2.7)
        ax.text(float(t), -.17, decimal(t, 1), size=12, color=INK, ha='center', va='center')


def plot(folder: Path, destination: Path):
    values = examples(folder)
    fig = plt.figure(figsize=(15, 8.3), facecolor='white')

    def text(y, s, size, color=INK, bold=False):
        fig.text(.045, y, s, size=size, color=color, weight='bold' if bold else 'regular',
                 ha='left', va='center')

    text(.931, 'Why both calibration endpoints matter', 24, bold=True)
    text(.87, 'All six ranges are 0.002 µm wide and include both endpoints. Numbers count pairs of records '
         'that can agree on the same map.', 12.7, MUTED)
    text(.825, 'The grid spacing is 0.8 µm. Horizontal alignment is hidden. The two vertical phases can differ '
         'by at most 0.001 µm.', 12.7, MUTED)
    for y in (.779, .357):
        fig.add_artist(Line2D([.045, .955], [y, y], transform=fig.transFigure, color=LINE, lw=1))
    for x, spec in zip((.045, .52), PANELS, strict=True):
        panel(fig.add_axes([x, .385, .443, .374]), *spec, values)
    text(.302, 'When the shift is exact', 15.5, bold=True)
    fig.text(.955, .301, 'At the four circles, both conflict counts are zero.', size=12.4, color=MUTED,
             ha='right', va='center')
    exact(fig.add_axes([.045, .104, .91, .156]), values)
    text(.048, 'All cases keep both starting heights, four movements and all four reference counts. '
         'The centers are at −s. Lengths are in µm.', 12, MUTED)
    fig.savefig(destination, dpi=128, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
