"""R432. How one magnitude rules out the wrong side of a count threshold."""
import argparse
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_lag_report import LINE, PALETTE
from .plot_ring_remainder import read
from .ring_lag_report_regions import minimum
from .ring_lag_steps import Interval, NEG, POS, UNRESOLVED
from .ring_lag_steps_audit import compare
from .ring_lag_steps_cases import scenarios

X, Y, Z, W = map(F, ('.10', '.15', '.20', '.25'))
CAPTIONS = {'1': '1 count suffices', '2': '2 counts suffice', '4': '4 counts needed',
            'fail': 'Even 4 can match'}


def evidence(folder, label):
    """Bind the displayed windows, open limits and consequences to the saved cases."""
    name = label+'-paired'
    (steps, t), = [(s, r) for n, s, r in scenarios() if n == name]
    i = 1 if label == 'A' else 2
    rows = [r for r in read(folder, 'windows') if r['scenario'] == name and int(r['pair']) == i]

    def span(r, prefix=''):
        a, b, l, h = [r[prefix+k] for k in ('lo', 'hi', 'left', 'right')]
        return Interval(F(a), F(b), l == '1', h == '1')

    windows = [span(r) for r in rows]
    if ([r['side'] for r in rows] != ['plus', 'minus', 'common']
            or windows != [(Y, Z, True, True), (X, Z, True, True) if i == 1 else (Y, W, True, True),
                           (Y, Z, True, True)]):
        raise ValueError('wrong calibration windows')
    if i == 1:
        target = F('-.175'), F('.0255'), NEG
        expected = {'paired': ('2', (Y, Z)), 'separate': ('fail', (X, Z))}
    else:
        target = F('.35'), W, UNRESOLVED
        expected = {'paired': ('1', (X, Z)), 'separate': ('4', (X, W))}
    if (t.ell, t.eta, t.direction) != target:
        raise ValueError('changed target')
    for step, d in zip(steps, ((UNRESOLVED, UNRESOLVED), (POS, NEG)), strict=True):
        if (step.forward.direction, step.backward.direction) != d:
            raise ValueError('changed directions')
    if steps[2-i].lo != steps[2-i].hi or steps[2-i].lo != (Z if i == 1 else X):
        raise ValueError('changed exact companion')
    result = compare(steps, t)
    bars = {}
    for mode, (cost, limits) in expected.items():
        summary, = [r for r in read(folder, 'summary') if r['scenario'] == name and r['mode'] == mode]
        row, = [r for r in read(folder, 'bands') if r['scenario'] == name and r['mode'] == mode]
        z, = result[mode].zones
        bars[mode] = span(row, 'minus_'), cost
        if (z.order != 'free' or z.minus != bars[mode][0] or z.minus != (*limits, True, False)
                or z.plus != result['paired'].zones[0].minus or summary['signed'] != cost
                or minimum(result[mode].union, {1425}) != cost):
            raise ValueError('wrong edge limits or count')
        reach = Y if i == 1 else Z
        for tile, masks in result[mode].pieces:
            if tile.minus.lo < reach < tile.minus.hi:
                raise ValueError('tile straddles a threshold')
            right = tile.minus.lo >= reach
            local = ('2' if right else 'fail') if i == 1 else ('4' if right else '1')
            if (tile.minus.hi == reach and tile.minus.right) or minimum(masks, {1425}) != local:
                raise ValueError('wrong local answer')
    return windows, bars


def plot(folder: Path, destination: Path):
    fig = plt.figure(figsize=(13.6, 9.5))

    def text(x, y, words, size=12, color=INK, bold=False, ha='left'):
        fig.text(x, y, words, va='center', ha=ha, fontsize=size, color=color,
                 weight='bold' if bold else 'normal')

    def rule(y):
        fig.add_artist(Line2D([.045, .955], [y, y], color=LINE, lw=1.15))

    def axis(x, y, rows):
        ax = fig.add_axes([x+.105, y, .313, .138 if rows == 3 else .112])
        ax.set(xlim=(.091, .259), ylim=(.40, rows+.60))
        ax.axis('off')
        for t in (.10, .15, .20, .25):
            ax.plot([t, t], [.45, rows+.55], lw=1, color=LINE, zorder=1)
            ax.text(t, .08, f'{t:.2f}', ha='center', va='center', color=MUTED, fontsize=11)
        return ax

    def bar(ax, y, label, interval, color, bold=False):
        ax.text(.085, y, label, color=color, ha='right', va='center', fontsize=11.5,
                weight='bold' if bold else 'normal')
        lo, hi = float(interval.lo), float(interval.hi)
        ax.plot([lo, hi], [y, y], lw=5 if bold else 3.4, color=color, solid_capstyle='butt', zorder=3)
        for t, filled in ((lo, interval.left), (hi, interval.right)):
            ax.plot([t], [y], 'o', ms=8, markerfacecolor=color if filled else 'white',
                    markeredgecolor=color, markeredgewidth=1.9, zorder=4)

    text(.045, .955, 'NARROW    /    POSITIONS AND BOTH SIGNED CHANGES IN CIRCULATION', 10, TEAL, True)
    text(.045, .900, 'Equal and opposite steps can reduce the number of counts needed', 20, bold=True)
    text(.045, .850, 'Each example uses one fixed direction band around a checked zero. '
         'All distances are in µm.', 12, MUTED)
    rule(.814)
    fig.add_artist(Line2D([.50, .50], [.124, .783], color=LINE, lw=1))
    for label, x in (('A', .045), ('B', .53)):
        a = label == 'A'
        windows, bars = evidence(folder, label)
        title = 'A    Negative target' if a else 'B    Unresolved target'
        reading = '−0.175 ± 0.0255' if a else '+0.35 ± 0.25'
        text(x, .767, title, 16, bold=True)
        text(x+.42, .767, reading, 12, ha='right')
        text(x, .717, 'Both calibration steps are unresolved.' if a else
             'The calibration steps resolve as positive and negative.', 12)
        text(x, .677, 'The other pair resolves both signs at exactly 0.20.' if a else
             'The other pair is unresolved at exactly 0.10.', 11.6, MUTED)
        text(x, .621, 'Magnitudes allowed by each reading', 12.3, bold=True)
        ax = axis(x, .462, 3)
        ax.add_patch(Rectangle((float(Y), .45), float(Z-Y), 3.1, color='#e1f4f0', lw=0))
        for y, tag, s in zip((3, 2, 1), ('+ step', '− step', 'Shared'), windows, strict=True):
            bar(ax, y, tag, s, TEAL if y == 1 else MUTED, y == 1)
        text(x, .394, 'Possible distances to the negative edge', 12.3, bold=True)
        ax = axis(x, .26, 2)
        low, high = (X, Y) if a else (Z, W)
        ax.add_patch(Rectangle((float(low), .45), float(high-low), 2.1,
                               color=PALETTE[bars['separate'][1]][1], lw=0))
        for y, tag, mode in ((2, 'Separate', 'separate'), (1, 'Paired', 'paired')):
            s, cost = bars[mode]
            bar(ax, y, tag, s, PALETTE[cost][0], True)
        text(x, .182, 'Separate · '+CAPTIONS[bars['separate'][1]], 11.5, PALETTE[bars['separate'][1]][0], True)
        text(x+.42, .182, 'Paired · '+CAPTIONS[bars['paired'][1]],
             11.5, PALETTE[bars['paired'][1]][0], True, 'right')
        text(x, .141, 'Equal steps rule out distances below 0.15.' if a else
             'Equal steps rule out 0.20 itself and everything above.', 11.4)
    rule(.108)
    text(.045, .070, 'Filled ends are included. Open ends are excluded.', 11.5, bold=True)
    text(.045, .032, 'Pairing removes the shaded part of each lower chart. '
         'A count choice must rule out a match for every remaining band.', 11.1, MUTED)
    fig.savefig(destination, dpi=128, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
