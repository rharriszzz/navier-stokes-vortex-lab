"""Exceptional origin shifts for two ordered reference gaps at 0.8 µm."""
import argparse
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from .plot_ring_flight import LINE
from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_order import RUST
from .plot_ring_remainder import read


def plot(folder: Path, destination: Path):
    d = F(4, 5)
    rows = [r for r in read(folder, 'results') if F(r['delta']) == d
            and r['field'] == 'gaps' and r['mode'] == 'fixed']
    fixed = sorted((F(r['sample']), r) for r in rows if int(r['singleton']))
    interior = [r for r in rows if not int(r['singleton'])]
    if len(fixed) != 4 or len(interior) != 4 or fixed[2][0] != d/2:
        raise ValueError('unexpected partition')
    fixed.append((d, fixed[0][1]))
    fig = plt.figure(figsize=(13.8, 7.9))

    def text(x, y, s, size=12, color=INK, bold=False, ha='center'):
        fig.text(x, y, s, ha=ha, va='center', size=size, color=color,
                 weight='bold' if bold else 'normal')

    def line(x, y, u, v, color=LINE, lw=1, ls='-'):
        fig.add_artist(Line2D([x, u], [y, v], transform=fig.transFigure,
                              color=color, ls=ls, lw=lw, solid_capstyle='butt'))

    def dot(x, y, color, filled):
        fig.add_artist(Line2D([x], [y], transform=fig.transFigure, marker='o',
                              mfc=color if filled else 'white', mec=color, mew=2.1, ms=9.5))

    def pos(offset):
        return .235 + .668 * float(offset/d)

    text(.04, .933, 'A reference can work at a half step and fail just beside it',
         20.2, bold=True, ha='left')
    text(.04, .864, 'Spacing 0.8 µm   ·   Both gap counts saved   ·   The relative shift is known. '
         'The alignment of the outlines is hidden.', 12, MUTED, ha='left')
    line(.04, .814, .96, .814)
    text(.04, .75, 'Conflicts on ten maps', 12.5, bold=True, ha='left')
    for offset, _ in fixed:
        x = pos(offset)
        text(x, .75, f'{float(offset):g}', 12, MUTED)
        line(x, .245, x, .713)
    for key, y, height, color, label in [('hidden', .474, .197, TEAL, 'Four movements'),
                                         ('signed', .264, .119, RUST, 'Plus circulation')]:
        text(.04, y+height*.59, label, 12.3, color, True, 'left')
        peak = int(interior[0][key])
        line(pos(0), y, pos(d), y)
        for r in interior:
            if int(r[key]) != peak:
                raise ValueError('expected a constant count between events')
            a, b = pos(F(r['lower'])), pos(F(r['upper']))
            line(a, y+height, b, y+height, color, 3.6)
            text((a+b)/2, y+height+.027, str(peak), 12.5, color, True)
        for offset, r in fixed:
            n, x = int(r[key]), pos(offset)
            at = y+height*n/peak
            if n != peak:
                line(x, at, x, y+height, color, 1.2, (0, (2, 3)))
                dot(x, y+height, color, False)
            dot(x, at, color, True)
            if n != peak:
                text(x+.014, at, str(n), 12, color, True, 'left')
    text(pos(d/2), .189, 'Relative shift of the reference (µm)     ·     A shift of 0.8 µm returns to zero.',
         11.5, MUTED)
    line(.04, .135, .96, .135)
    text(.04, .087, 'Read the filled point at an exact shift. The open point shows the value reached '
         'on either side.', 11.8, INK, True, 'left')
    text(.04, .042, 'Each conflict joins one incompatible pair of estimates to one accurate pair on the same map. '
         'The reference stays fixed during both drawings.', 11.2, MUTED, ha='left')
    fig.savefig(destination, dpi=128, facecolor='white')
    plt.close(fig)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
