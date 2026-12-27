"""Plot simultaneous uncertainty in alignment and common reference location."""
import argparse
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from .plot_ring_flight import LINE
from .plot_ring_map import GOLD, INK, MUTED, RED, TEAL
from .plot_ring_remainder import read


def plot(folder: Path, destination: Path):
    records = [r for r in read(folder, 'results') if r['kept'] == 'both']
    fig = plt.figure(figsize=(14, 8))

    def text(x, y, s, size=12, color=INK, bold=False, ha='left'):
        fig.text(x, y, s, ha=ha, va='center', size=size, color=color,
                 weight='bold' if bold else 'normal')

    def line(x1, x2, y, color, width):
        fig.add_artist(Line2D([x1, x2], [y, y], transform=fig.transFigure,
                             lw=width, color=color, solid_capstyle='butt'))

    text(.05, .934, 'Two small uncertainties together can hide a difference', 22, bold=True)
    text(.05, .867, 'Possible conflicts on ten maps with all four signed movements and both starting heights saved. '
         'The horizontal alignment is unknown.', 12, MUTED)
    panels = [(F(4, 5), '0', '0.8 µm  ·  Gaps omitted'), (F(4, 5), '1', '0.8 µm  ·  Gaps saved'),
              (F(9, 10), '1', '0.9 µm  ·  Gaps saved')]
    for n, (d, g, title) in enumerate(panels):
        rows = [r for r in records if F(r['delta']) == d and r['gaps'] == g]
        if len(rows) != (15, 9, 25)[n]:
            raise ValueError('missing allowance region')
        left = .10 + .303*n
        w = .238
        text(left+w/2, .77, title, 14, bold=True, ha='center')
        ax = fig.add_axes([left, .305, w, w*14/8])
        h = float(d/2)
        ax.set(xlim=(0, h), ylim=(0, h), aspect='equal')
        ax.spines[:].set_visible(False)
        ticks = (0, .2, h)
        for set_ticks in (ax.set_xticks, ax.set_yticks):
            set_ticks(ticks, [f'{x:g}' for x in ticks])
        ax.tick_params(length=0, pad=8, labelsize=11.2, colors=MUTED)
        if n == 0:
            ax.set_ylabel('Relative phase bound ν (µm)', color=INK, fontsize=12, labelpad=9)
        ax.set_xlabel('Center shift bound ρ (µm)', color=INK, fontsize=12, labelpad=10)
        for r in rows:
            l, u, b, t = (float(F(r[k])) for k in ('r_min', 'r_max', 'v_min', 'v_max'))
            count = int(r['hidden'])
            if count not in (0, 36, 66) or (count == 0) != (u == 0 or t == 0):
                raise ValueError('unexpected boundary')
            if l < u and b < t:
                fill = '#fae9c9' if count == 36 else '#f6cabb'
                ax.add_patch(Rectangle((l, b), u-l, t-b, facecolor=fill, lw=0))
            if count == 0:
                ax.plot([l, u], [b, t], c=TEAL, lw=4.6, solid_capstyle='butt', clip_on=False, zorder=4)
        high = [r for r in rows if int(r['hidden']) == 66]
        if high:
            r, v = (min(float(F(p[k])) for p in high) for k in ('r_min', 'v_min'))
            ax.plot([r, r, h], [h, v, v], c=GOLD, lw=1.8, ls=(0, (3, 2)))
            ax.text((r+h)/2, (v+h)/2, '66', ha='center', va='center',
                    weight='bold', size=23, color=RED)
        for x, y in [[(.1, .2)], [(.2, .2)], [(.1, .325), (.325, .1)]][n]:
            ax.text(x, y, '36', ha='center', va='center', weight='bold', size=23, color=GOLD)
    line(.05, .95, .178, LINE, 1)
    line(.05, .084, .128, TEAL, 4.6)
    text(.096, .128, 'Zero conflicts if either bound is zero.', 12.2, TEAL, True)
    text(.5, .128, 'Dashed edges still give 36 when both bounds are positive.', 11.7, INK)
    text(.05, .066, 'Each side has two gap counts, one below and one above its center. '
         'Requiring both signed circulation changes leaves three conflicts in either shaded region.',
         11.05, MUTED)
    fig.savefig(destination, dpi=128, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
