"""Compare the same grids before and after accounting for each reading's area."""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt

from .plot_ring_map import INK, MUTED, TEAL, GOLD


def plot(folder: Path, destination: Path):
    with (folder/'gains.csv').open() as stream:
        data = list(csv.DictReader(stream))
    if len(data) != 48:
        raise ValueError('incomplete grid pairs')
    fig = plt.figure(figsize=(11.7, 6.4))

    def label(x, y, s, size=11, color=INK, bold=False, ha='left'):
        fig.text(x, y, s, fontsize=size, color=color, ha=ha, va='center',
                 weight='bold' if bold else 'normal')

    label(.045, .925, 'The same sixteen readings can recover the missed estimate', 18.3, bold=True)
    label(.045, .845, '0.5 mm square averages on a 0.5 mm grid. Each row uses one grid position. '
          'The dots show absolute error as a share of the slowing.', 10.8, MUTED)
    label(.15, .747, 'Treat each mean as a point', 11.6, GOLD, True)
    label(.485, .747, 'Match each square average', 11.6, TEAL, True)
    for col, (label_id, text) in enumerate((('gap_low', '7 mm gap'), ('gap_high', '9 mm gap'))):
        left = .145+col*.43
        label(left+.177, .663, text, 12.8, INK, True, 'center')
        ax = fig.add_axes([left, .264, .358, .356])
        ax.axvspan(.77, 1., color='#e9f4f1')
        ax.axvline(1., ls='--', lw=1.2, color=INK)
        rows = [r for r in data if r['release'] == label_id and float(r['width_mm']) == .5]
        for i, r in enumerate(rows):
            y = 3-i
            vals = [abs(float(r[p+'_pct'])) for p in ('old', 'new')]
            ax.plot(vals, [y]*2, lw=2, color='#9bacb1', zorder=1)
            for v, p, c, mk in zip(vals, ('old', 'new'), (GOLD, TEAL), ('o', 's'), strict=True):
                ax.errorbar(v, y, xerr=float(r['error_'+p+'_pct']), color=c, fmt=mk,
                            markersize=5.6, capsize=6, lw=1.4, zorder=3)
        ax.set(xlim=(.77, 1.05), ylim=(-.5, 3.5), yticks=range(4),
               yticklabels=['Both axes', 'Horizontal', 'Vertical', 'No shift'] if col == 0 else ['']*4,
               xticks=[.8, .85, .9, .95, 1., 1.05],
               xticklabels=['0.80%', '0.85%', '0.90%', '0.95%', '1%', '1.05%'])
        ax.spines[:].set_visible(False)
        ax.tick_params(labelsize=10, length=0, pad=8, colors=INK)
        ax.set_xlabel('Less error at all four positions' if col == 0 else 'More error at all four positions',
                      fontsize=11.2, color=INK, labelpad=11)
    label(.045, .094, 'A shift is half a cell. Whiskers show numerical sensitivity. Shading ends at the '
          '1% target. The 8 mm gap is in the table.', 10.6)
    label(.045, .045, 'All 36 tested combinations of width, gap and position met the target with '
          'the reconstruction that uses the square width.', 10.6, MUTED)
    fig.savefig(destination, dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
