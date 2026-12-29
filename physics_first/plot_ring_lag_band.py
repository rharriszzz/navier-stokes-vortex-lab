"""R429. Which Narrow guarantees survive a direction unresolved near zero?"""
import argparse
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from .plot_ring_flight import LINE
from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_remainder import read
from .ring_lag_band import COUNTS, H, plans
from .ring_lag_band_regions import band_cuts, limits

BLUE, GOLD = '#245789', '#90440b'
MINT, SAND = '#d5f1e9', '#ffeed8'
A, B, V, R = map(F, ('-.35', '-.25', '.25', '.025'))
E, W = F('.001'), F('.2')


def evidence(folder):
    """Check every plotted interval against direct marks and the worked cases."""
    signed, = [row for row in read(folder, 'geometry') if row['signed_orders']]
    if (signed['geometry'], signed['signed_orders']) != ('1425', '13285 16435 19375'):
        raise ValueError('Narrow comparisons')
    pair = tuple(map(int, signed['drawings'].split()))
    matrix = []
    for label, p in (('outer', (A, B, V)), ('cross', (-E, E, W))):
        if band_cuts(*p) != (0, H):
            raise ValueError('unrepresented band boundary')
        for tau in (0, H):
            paths = plans(pair, *p, tau)
            rules = [limits(1425, *p, tau, key).band for key in COUNTS]
            if rules != [paths[k].onset if paths[k] else None for k in COUNTS]:
                raise ValueError('inconsistent onsets')
            if any(q and (q.radius not in (0, R) or q.radius and q.attained) for q in rules):
                raise ValueError('unrepresented error boundary')
            def least(eta):
                return next((str(len(COUNTS[k])) for k, q in zip(COUNTS, rules, strict=True)
                             if not q or not q.admits(eta)), 'fail')
            data = [least(eta) for eta in (0, R, H)]
            matrix.append(data)
            for row in read(folder, 'minimum'):
                if row['comparison'] != 'combined' or not row['report'].startswith(label+'-'):
                    continue
                if tuple(F(row[k]) for k in ('a', 'b', 'nu')) != p or bool(F(row['tau'])) != bool(tau):
                    continue
                if row['band'] != least(F(row['eta'])):
                    raise ValueError('worked minimum')
        row, = [r for r in read(folder, 'worked') if r['report'] == label and F(r['tau']) == E/2]
        x, y, ell, eta = (F(row[k]) for k in ('lag_a', 'lag_b', 'ell', 'eta'))
        if (x, y, ell, eta) != (E/2, -E/2, 0, E/2):
            raise ValueError('worked offset pair')
        if (row['category_a'], row['category_b'], row['same_category']) != ('unresolved', 'unresolved', '1'):
            raise ValueError('unresolved contacts')
        if any(row[k+'_a'] != row[k+'_b'] for k in ('start', 'steps', 'gaps')):
            raise ValueError('unequal observations')
    return matrix, (y, ell, x)


def plot(folder, destination):
    matrix, offsets = evidence(folder)
    fig = plt.figure(figsize=(13.8, 8.55))

    def label(x, y, text, size=12, color=MUTED, bold=False, align='left'):
        fig.text(x, y, text, size=size, color=color, ha=align, va='center',
                 weight='bold' if bold else 'normal')

    def line(y):
        fig.add_artist(Line2D([.043, .957], [y, y], lw=1.1, color=LINE))

    label(.043, .943, 'A narrow unresolved band can erase the guarantee', 23.5, INK, True)
    label(.043, .889, 'Least reference counts that separate all three Narrow comparisons for every report, '
          'with both signed circulation changes.', 12.1)
    label(.043, .815, 'Shift interval and offset bound', 12, INK, True)
    label(.347, .815, 'Direction', 12, INK, True)
    label(.957, .815, 'Reading error limit η   ·   All lengths in µm', 12, INK, True, 'right')
    left, width = .478, .160
    for j, text in enumerate(('η = 0', '0 < η ≤ 0.025', '0.025 < η ≤ 0.4')):
        label(left+(j+.5)*width, .76, text, 12.2, INK, True, 'center')
    for y, title, details in ((.655, 'A    Away from zero', '−0.35 ≤ s ≤ −0.25    ·    ν = 0.25'),
                              (.497, 'B    Across zero', '−0.001 ≤ s ≤ 0.001    ·    ν = 0.20')):
        label(.043, y+.019, title, 14, INK, True)
        label(.043, y-.024, details, 11.8)
    for i, (y, row) in enumerate(zip((.69, .621, .532, .463), matrix, strict=True)):
        label(.347, y, 'Exact sign' if i % 2 == 0 else 'Any τ > 0', 12.4, INK, bool(i % 2))
        for j, answer in enumerate(row):
            lose = answer == 'fail'
            fig.add_artist(Rectangle((left+j*width+.002, y-.032), width-.004, .064,
                           facecolor=SAND if lose else MINT, edgecolor='none'))
            label(left+(j+.5)*width, y, 'Can match' if lose else answer+' counts',
                  12.3, GOLD if lose else TEAL, True, 'center')
    label(.043, .384, 'The direction is unresolved within ±τ of zero. “Can match” means even saving all four counts can fail.', 12, INK)
    line(.344)
    label(.043, .294, 'Both true offsets can give the same report', 16, INK, True)
    label(.957, .294, 'Example in A and B   ·   τ = η = 0.0005 µm', 12, MUTED, False, 'right')

    ax = fig.add_axes([.044, .103, .912, .152])
    lo, mid, hi = map(float, offsets)
    ax.set_xlim(1.8*lo, 1.8*hi)
    ax.set_ylim(0, 1)
    ax.set_axis_off()
    ax.axvspan(lo, hi, .35, .67, color=MINT)
    ax.plot([1.76*lo, 1.76*hi], [.51, .51], color='#7d94a1', lw=1.6)
    ax.plot([lo, hi], [.51, .51], lw=3.8, color=TEAL)
    for x, title in ((lo, 'Drawing 0 → 23'), (hi, 'Drawing 15 → 23')):
        ax.plot(x, .51, 'o', color=BLUE, mec='white', mew=1.5, ms=13)
        ax.text(x, .865, title, ha='center', va='center', size=12.5, weight='bold', color=BLUE)
        ax.text(x, .14, f'{x:+.4f}'.replace('-', '−'), ha='center', va='center',
                size=12.6, weight='bold', color=BLUE)
    ax.plot(mid, .51, 'D', ms=11, color=TEAL, mec='white', mew=1.4)
    for y, text in ((.865, 'Unresolved'), (.14, 'Reading 0')):
        ax.text(mid, y, text, ha='center', va='center', size=12.5, weight='bold', color=TEAL)
    for x, text in ((1.45*lo, 'Negative'), (1.45*hi, 'Positive')):
        ax.text(x, .7, text, ha='center', color=MUTED, size=11.5)
    label(.043, .059, 'Both edges are included. The two offsets can move arbitrarily close to zero while the saved records still agree.', 12.3, INK)
    fig.savefig(destination, dpi=128, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
