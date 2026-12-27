"""A larger gap can disappear when both numbers round to one decimal place."""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from .plot_ring_flight import LINE
from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_order import RUST
from .plot_ring_remainder import read


def examples(folder):
    rows = read(folder, 'wide')
    for label in ('close', 'first'):
        a, b = sorted((r for r in rows if r['example'] == label), key=lambda r: r['digits'])
        if a['far_a'] != a['far_b'] or b['far_a'] != b['far_b']:
            raise ValueError('expected identical far movements')
        x, y = (float(a[k+'_um']) for k in ('f_a', 'f_b'))
        for r in (a, b):
            scale = 10**int(r['digits'])
            if [round(u*scale) for u in (x, y)] != [int(r[k]) for k in ('facing_a', 'facing_b')]:
                raise ValueError('unexpected Wide example')
        yield float(a['delta']), x, y, int(a['matched'])


def movement_scale(ax, values):
    ax.spines[:].set_visible(False)
    ax.set(xlim=(-.8, -.565), ylim=(-.65, 2.12))
    ax.set_xticks([])
    ax.set_yticks([])
    for left, right, label, fill in [(-.8, -.75, '−0.8', '#f4f5f8'),
                                     (-.75, -.65, '−0.7', '#f9ede4'),
                                     (-.65, -.565, '−0.6', '#e7f3f3')]:
        ax.axvspan(left, right, color=fill)
        ax.text((left+right)/2, 1.85, label, size=14.5, color=INK, weight='bold', ha='center')
    for x, label in [(-.75, '−0.75'), (-.65, '−0.65')]:
        ax.axvline(x, color=MUTED, ls=(0, (3, 3)), lw=1.1)
        ax.text(x, -.9, label, color=MUTED, ha='center', size=11.2)
    for y, (d, a, b, match) in zip((1.14, .13), values, strict=True):
        ax.plot([a, b], [y, y], color=MUTED, lw=1.75)
        for x, color, marker in [(a, RUST, 'o'), (b, TEAL, 's')]:
            ax.plot(x, y, marker, color=color, mec='white', mew=1.5, ms=10.8)
            ax.text(x+.003 if x < -.73 else x, y-.36, f'−{abs(x):.4f}', color=color, weight='bold',
                    size=11.4, va='center', ha='center')


def matching_ranges(ax, folder):
    rows = [r for r in read(folder, 'ranges') if r['problem'] == 'pairs'
            and r['case'] == 'all' and r['measurement'] == 'combined']
    if len(rows) != 3 or any(int(r['sample_orders']) != 3 for r in rows):
        raise ValueError('missing signed matches')
    ax.spines[:].set_visible(False)
    ax.set(xlim=(.489, .722), ylim=(-.36, 1.3))
    ax.set_yticks([])
    ticks = [.50, .54, .58, .62, .66, .70]
    ax.set_xticks(ticks, [f'{q:.2f}' for q in ticks])
    ax.tick_params(length=0, pad=4, colors=MUTED, labelsize=10.7)
    ax.set_xlabel('Distance between image marks (µm)', size=11.4, labelpad=10, color=MUTED)
    ax.plot([.49, .72], [.38]*2, lw=1.2, color=LINE)
    for x in ticks:
        ax.plot([x, x], [-.21, .37], color=LINE, lw=1)
    for sign, r in zip(('−0.7', '−0.8', '−0.9'), rows, strict=True):
        a, b = float(r['lo_um']), float(r['hi_um'])
        ax.plot([a, b], [.38]*2, lw=4.6, color=INK)
        for v, key in [(a, 'left'), (b, 'right')]:
            fill = INK if int(r[key]) else 'white'
            ax.plot(v, .38, 'o', mfc=fill, mec=INK, mew=1.9, ms=8.2)
        ax.text((a+b)/2, .97, sign+' µm', size=12.6, color=INK, weight='bold', ha='center')


def plot(folder: Path, destination: Path):
    fig = plt.figure(figsize=(14.6, 9.0))

    def text(x, y, s, size=12, color=INK, bold=False, ha='left'):
        fig.text(x, y, s, size=size, ha=ha, va='center', color=color,
                 weight='bold' if bold else 'normal')

    def rule(x, y, u, v):
        fig.add_artist(Line2D([x, u], [y, v], transform=fig.transFigure, lw=1, color=LINE))

    text(.045, .938, 'A larger gap can disappear when we keep one decimal place', 21, bold=True)
    text(.045, .879, 'Two pairs of drawings on Wide. The far readings agree. '
         'Both signed circulation changes can agree within their numerical ranges.', 12.1, MUTED)
    for x, label, color, symbol in [(.053, '13 → 17', RUST, 'o'), (.187, '23 → 12', TEAL, 's')]:
        fig.add_artist(Line2D([x], [.809], marker=symbol, mfc=color, mec=color,
                              ms=8.3, transform=fig.transFigure))
        text(x+.014, .809, label, 12, color, True)
    text(.343, .809, 'Facing movement along flight (µm)', 12, INK, True)
    text(.698, .809, 'Shading groups equal displays', 11.7, MUTED)
    rule(.045, .776, .955, .776)
    values = list(examples(folder))
    movement_scale(fig.add_axes([.211, .481, .487, .262]), values)
    text(.045, .724, 'Image increment', 11.6, MUTED)
    text(.738, .724, 'Reported facing values', 11.6, MUTED)
    for y, (d, a, b, match) in zip((.65, .554), values, strict=True):
        text(.045, y, f'{d:.3f} µm', 14, INK, True)
        text(.045, y-.034, f'Gap {b-a:.4f} µm', 11.4, MUTED)
        text(.738, y, f'−{abs(a):.1f}    and    −{abs(b):.1f} µm', 14, INK, True)
        text(.738, y-.034, 'Same reading' if match else 'Different readings', 11.6, RUST if match else TEAL)
    rule(.045, .411, .955, .411)
    text(.045, .364, 'When can both pairs give the same report?', 14.2, INK, True)
    text(.045, .317, 'Some shared offsets work in each of these three ranges.', 11.8, MUTED)
    for x, fill, label in ((.635, INK, 'Included'), (.793, 'white', 'Excluded')):
        fig.add_artist(Line2D([x], [.343], marker='o', mfc=fill, mec=INK, ms=7.5, mew=1.65,
                              transform=fig.transFigure))
        text(x+.015, .343, label, 11.6)
    matching_ranges(fig.add_axes([.067, .161, .87, .122]), folder)
    rule(.045, .082, .955, .082)
    text(.045, .041, 'Saving hundredths separates all such comparisons on these ten maps '
         'for image increments through 1 µm.', 11.9, INK)
    fig.savefig(destination, dpi=128, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
