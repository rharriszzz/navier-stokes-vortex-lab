"""Compare direct measurements with the predicted full range at each gap."""
import argparse
import csv
import math
from pathlib import Path

import matplotlib.pyplot as plt

from .plot_ring_map import INK, MUTED, TEAL, GOLD


def plot(folder: Path, destination: Path):
    with (folder/'checks.csv').open() as stream:
        rows = {(r['release'], r['case']): r for r in csv.DictReader(stream)}
    fig = plt.figure(figsize=(12.2, 6.))
    def label(x, y, text, size=11, color=INK, bold=False, ha='left'):
        fig.text(x, y, text, ha=ha, va='center', color=color, fontsize=size,
                 weight='bold' if bold else 'normal')
    label(.043, .922, 'Twelve direct measurements fit inside the predicted limits', 19, bold=True)
    label(.043, .837, 'The green band covers all positions and widths. Each panel uses a different '
          'scale for the signed error in the estimated slowing.', 11.2, MUTED)
    for n, name in enumerate(('Lower prediction', 'Upper prediction', 'Narrow square', 'Wide square')):
        label(.043, .615-.105*n, name, 11, INK if n < 2 else TEAL, True)
    for i, g in enumerate(('gap_low', 'nominal', 'gap_high')):
        left = .211+i*.254
        label(left+.112, .730, f'{i+7} mm gap', 13, bold=True, ha='center')
        ax = fig.add_axes([left, .2475, .224, .42])
        r = rows[g, 'upper']
        x, y = float(r['low_lower']), float(r['high_upper'])
        ax.axvspan(x, y, color='#dff1ed')
        for v in (x, y):
            ax.axvline(v, color=TEAL, lw=1)
        for j in range(3):
            ax.axhline(j+.5, color='white', lw=1.6)
        for j, k in enumerate(('lower', 'upper', 'narrow', 'wide')):
            r = rows[g, k]
            v, a, b = [float(r[s+'direct_pct']) for s in ('', 'low_', 'high_')]
            color = INK if j < 2 else TEAL
            ax.plot([a, b], [3-j]*2, color=color, lw=2)
            ax.plot([a, b], [3-j]*2, color=color, marker='|', markersize=11, lw=0)
            ax.scatter(v, 3-j, color=color, s=17, zorder=5)
            right = v > (x+y)/2
            dx = (-1 if right else 1)*.073*(y-x)
            ax.text(v+dx, 3-j, f'{v:+.4f}%'.replace('-', '−'), fontsize=10, color=color,
                    ha='right' if right else 'left', va='center')
        ax.set(xlim=(x-.03*(y-x), y+.03*(y-x)), ylim=(-.5, 3.5), yticks=[],
               xticks=[x, y], xticklabels=[f'{v:+.5f}%'.replace('-', '−') for v in
                   (math.floor(1e5*x)/1e5, math.ceil(1e5*y)/1e5)])
        for tick, side in zip(ax.get_xticklabels(), ('left', 'right'), strict=True):
            tick.set_ha(side)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=8, labelcolor=MUTED, labelsize=9.8)
    label(.043, .124, 'Top two rows use 0.5 mm squares at the predicted extremes. '
          'The other two use widths of 0.1875 mm and 0.46875 mm.', 10.9, MUTED)
    label(.043, .054, 'Whiskers show numerical sensitivity. Positive errors mean the estimate '
          'overstates the slowing.', 10.8, GOLD, True)
    fig.savefig(destination, dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
