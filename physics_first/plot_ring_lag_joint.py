"""R428. How one common sign changes the counts needed for every reading."""
import argparse
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from .plot_ring_flight import LINE
from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_remainder import read
from .ring_lag_joint import COUNTS, H, MODES, plans
from .ring_lag_joint_regions import limits

MINT, SAND = '#ccece5', '#ffecd2'
GOLD, BLUE = '#894607', '#235d96'
A, B, V, R = map(F, ('-.35', '-.25', '.25', '.025'))
C, W = F('.001'), F('.2')


def evidence(folder):
    """Bind each displayed interval to the saved selections and both open ends."""
    geom, = [r for r in read(folder, 'geometry') if r['signed_orders']]
    if (geom['geometry'], geom['signed_orders']) != ('1425', '13285 16435 19375'):
        raise ValueError('Narrow orders')
    pair = tuple(map(int, geom['drawings'].split()))
    outer = A, B, V
    central = -C, C, W
    costs = {}
    for p in (outer, central):
        direct = plans(pair, *p)
        rule = [limits(1425, *p, k) for k in COUNTS]
        if [r.joint for r in rule] != [t.onset if t else None for t in direct.values()]:
            raise ValueError('joint threshold')
        cuts = sorted({F(0), H} | {t.radius for r in rule for t in r if t})
        if cuts != ([0, R, H] if p == outer else [0, H]):
            raise ValueError('unrepresented boundary')
        for row in read(folder, 'minimum'):
            if row['comparison'] != 'combined' or tuple(F(row[t]) for t in ('a', 'b', 'nu')) != p:
                continue
            eta = F(row['eta'])
            items = zip(*(r.decisions(eta) for r in rule), strict=True)
            least = [next((str(len(COUNTS[k])) for k, hit in zip(COUNTS, column, strict=True)
                           if not hit), 'fail') for column in items]
            if least != [row[m] for m in MODES]:
                raise ValueError('minimum')
            end = next(t for t in cuts if t >= eta)
            if least != costs.setdefault((p, end), least):
                raise ValueError('change within a column')
    matrix = [costs[p, eta][1:4] for p, eta in ((outer, 0), (outer, R), (outer, H),
                                                (central, 0), (central, H))]
    path = plans(pair, *outer)['all']
    if (path.onset != (R, False) or not path.reverse or path.lower.right or path.upper.left
            or (path.lower.hi, path.upper.lo) != (-W, F('-.15'))):
        raise ValueError('nearest open edges')
    gaps = {(F(r['left']), F(r['right'])) for r in read(folder, 'gaps')
            if tuple(F(r[k]) for k in ('a', 'b', 'nu')) == outer}
    if gaps != {(-W, F('-.15')), (F('.15'), W)}:
        raise ValueError('other direction')
    item, = [r for r in read(folder, 'worked') if r['report'] == 'negative']
    x, y, ell, eta = (F(item[k]) for k in ('lag_a', 'lag_b', 'ell', 'eta'))
    if (x, y, ell, eta) != (F('-.1495'), F('-.2005'), F('-.175'), F('.0255')):
        raise ValueError('common reading')
    return matrix, (path.lower.hi, ell, path.upper.lo)


def plot(folder, destination):
    matrix, gap = evidence(folder)
    fig = plt.figure(figsize=(13.8, 8.2))

    def label(x, y, text, size=12, color=MUTED, bold=False, align='left'):
        fig.text(x, y, text, size=size, color=color, ha=align, va='center',
                 weight='bold' if bold else 'regular')

    def line(x0, x1, y, color=LINE, lw=1.2):
        fig.add_artist(Line2D([x0, x1], [y, y], lw=lw, color=color))

    label(.044, .943, 'When does knowing the sign help?', 24, INK, True)
    label(.044, .889, 'Choose counts before seeing the offset. A match means all three Narrow comparisons '
          'can still agree with four counts.', 12.5)
    line(.044, .956, .849)
    label(.044, .803, 'Offset data', 14.5, INK, True)
    label(.044, .756, 'Error radius η in µm', 11.9)
    label(.235, .806, 'A    Shift from −0.35 to −0.25 µm', 15, INK, True)
    label(.235, .762, 'True offset magnitude at most 0.25 µm', 12.1)
    label(.684, .806, 'B    Shift across zero', 15, INK, True)
    label(.684, .762, '±0.001 µm shift, bound 0.20 µm', 12.1)
    line(.235, .653, .727, BLUE, 1.7)
    line(.684, .956, .727, TEAL, 1.7)
    ys = (.635, .56, .485)
    for y, name in zip(ys, ('Reading only', 'Sign only', 'Both together'), strict=True):
        label(.044, y, name, 13.3, INK, True)
    for x, caption, costs in zip((.235, .377, .519, .684, .822),
                                 ('η = 0', '0 < η ≤ 0.025', '0.025 < η ≤ 0.4', 'η = 0', '0 < η ≤ 0.4'),
                                 matrix, strict=True):
        label(x+.067, .693, caption, 11.5, INK, True, 'center')
        for y, cost in zip(ys, costs, strict=True):
            match = cost == 'fail'
            fig.add_artist(Rectangle((x, y-.033), .134, .066, transform=fig.transFigure,
                                     facecolor=SAND if match else MINT, lw=0))
            label(x+.067, y, 'Match' if match else 'Save '+cost, 13.4, GOLD if match else TEAL,
                  True, 'center')
    label(.044, .411, 'Two counts save lower facing and upper far. Four save both gaps on each side. '
          'All cases retain both signed circulation changes.', 11.8)
    line(.044, .956, .379)
    label(.044, .334, 'Why 0.025 µm still works in A', 16, INK, True)
    label(.956, .334, 'Negative true offsets   ·   Detail in µm', 12, MUTED, False, 'right')

    ax = fig.add_axes([.055, .15, .89, .139])
    ax.set_xlim(-.23, -.12)
    ax.set_ylim(0, 1)
    ax.set_axis_off()
    lo, mid, hi = map(float, gap)
    for x, edge, title in ((-.229, lo, 'Drawing 0 → 23'), (-.121, hi, 'Drawing 15 → 23')):
        ax.plot([x, edge], [.45, .45], lw=5, color=BLUE, solid_capstyle='butt')
        ax.plot(edge, .45, marker='o', mfc='white', mec=BLUE, mew=2.4, ms=11, zorder=4)
        ax.text((x+edge)/2, .76, title, ha='center', va='center', size=12.5, weight='bold', color=BLUE)
        ax.text(edge, .09, f'{edge:.3f}'.replace('-', '−'), ha='center', va='center',
                size=12.5, weight='bold', color=BLUE)
    ax.plot([lo, hi], [.45, .45], lw=2.3, color=TEAL, ls=(0, (4, 3)), zorder=1)
    ax.plot(mid, .45, 'D', color=TEAL, mec='white', mew=1, ms=11)
    ax.text(mid, .08, 'Reading −0.175', size=12.5, weight='bold', color=TEAL, ha='center', va='center')
    for x, y in ((lo, mid), (mid, hi)):
        ax.text((x+y)/2, .77, '0.025', size=12.5, weight='bold', color=TEAL, ha='center', va='center')
    label(.044, .116, 'The open ends exclude a gap of exactly 0.05 µm. The positive pair has the same limit.', 12.3, INK)
    label(.044, .073, 'At radius 0.0255 µm, true offsets −0.2005 and −0.1495 µm can both report −0.175 µm.', 12.3, INK)
    label(.956, .025, 'Model results   ·   0.8 µm recording grid', 10.8, MUTED, False, 'right')
    fig.savefig(destination, dpi=128, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
