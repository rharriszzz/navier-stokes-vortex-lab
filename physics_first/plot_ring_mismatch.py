"""Three sections of the two center-alignment bounds from R418 records."""
import argparse
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from .plot_ring_flight import LINE
from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_remainder import read

SHADES = ('#ddf3ef', '#fae4b9', '#c05a3e')


def section(rows, d):
    records = [r for r in rows if F(r['delta']) == d and r['mode'] == 'separate'
               and r['kept'] == 'both' and r['gaps'] == '1']
    corners = []
    for n in (36, 56):
        if not any(int(r['hidden']) == n for r in records):
            continue
        a = max(F(r['radius']) for r in records if F(r['mismatch']) == d and int(r['hidden']) < n)
        b = max(F(r['mismatch']) for r in records if F(r['radius']) == d/2 and int(r['hidden']) < n)
        corners.append((a, b, n))
    for r in records:
        count = max([0] + [n for a, b, n in corners if F(r['radius']) > a and F(r['mismatch']) > b])
        if count != int(r['hidden']) or int(r['signed']) != (3 if count else 0):
            raise ValueError('incorrect region')
    return corners


def plot(folder: Path, destination: Path):
    rows = read(folder, 'results')
    fig = plt.figure(figsize=(14, 8))

    def text(x, y, s, size=12, color=INK, bold=False, ha='left'):
        fig.text(x, y, s, ha=ha, va='center', size=size, color=color,
                 weight='bold' if bold else 'normal')

    text(.045, .932, 'How much does checking the difference between centers help?', 20, bold=True)
    text(.045, .864, 'Possible conflicts on the ten maps with both starting heights, all four movements '
         'and the two reference gaps per side.', 12, MUTED)
    for x, shade, label in zip((.045, .325, .635), SHADES, (
            '0    All pairs separated', '36    One-step differences', '56    One- and two-step differences')):
        fig.add_artist(Rectangle((x, .766), .021, .034, color=shade, transform=fig.transFigure))
        text(x+.030, .783, label, 11.6, INK, True)

    for i, (d, left) in enumerate(zip((F(7, 10), F(4, 5), F(9, 10)), (.086, .399, .712))):
        corners = section(rows, d)
        w, h = float(d/2), float(d)
        ax = fig.add_axes([left, .285, .241, .363], facecolor=SHADES[0])
        text(left, .695, f'{h:g} µm between marks', 13.7, bold=True)
        ax.set(xlim=(0, w), ylim=(0, h))
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=7, colors=MUTED, labelsize=10.7)
        ticks = sorted({0, w, *(float(r) for r, _, _ in corners), .2, .3})
        ax.set_xticks(ticks, [f'{v:g}' for v in ticks])
        ticks = sorted({0, h, *(float(m) for _, m, _ in corners), .2, .4, .6})
        ax.set_yticks(ticks, [f'{v:g}' for v in ticks])
        if not i:
            ax.set_ylabel('Bound on the difference (µm)', color=INK, fontsize=11.5, labelpad=10)
        for (r, m, _), color in zip(corners, SHADES[1:]):
            x, y = float(r), float(m)
            ax.add_patch(Rectangle((x, y), w-x, h-y, color=color))
            ax.plot([x, x, w], [h, y, y], lw=1.4, ls=(0, (3, 2)), color=INK)
        for (x, y), n, color in zip((((.19, .05), (.18, .37), (.325, .55)),
                                     ((.2, .1), (.25, .5)),
                                     ((.22, .05), (.26, .15), (.325, .55)))[i],
                                    ('0', '36', '56'), (TEAL, INK, 'white')):
            ax.text(x, y, n, ha='center', va='center', color=color, weight='bold', size=13)
    text(.52, .188, 'Bound on each center shift (µm)', 12.5, ha='center')
    fig.add_artist(Line2D([.045, .955], [.14, .14], transform=fig.transFigure, color=LINE, lw=1))
    text(.045, .091, 'On each dashed boundary use the smaller count. Both limits must be exceeded for the count to rise.',
         11.7, INK, True)
    text(.045, .044, 'Three conflicts also fit the signed circulation changes wherever 36 or 56 are possible. '
         'The two explanations may use different shifts.', 11.3, MUTED)
    fig.savefig(destination, dpi=128, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
