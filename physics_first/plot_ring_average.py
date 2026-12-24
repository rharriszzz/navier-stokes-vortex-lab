"""Show the averaging effect and its impact on the gap with the least room."""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt

from .plot_ring_map import INK, MUTED, TEAL, GOLD


def plot(folder: Path, destination: Path):
    with (folder/'comparison.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != 12:
        raise ValueError('unexpected square widths')
    fig = plt.figure(figsize=(11.8, 6.4))

    def label(x, y, s, size=11, color=INK, bold=False):
        fig.text(x, y, s, fontsize=size, color=color, weight='bold' if bold else 'normal', va='center')

    label(.045, .93, 'A wider reading nearly uses up the margin at 7 mm', 19, bold=True)
    label(.045, .85, 'Each reading averages the velocity inside a square centered exactly on the '
          'outline. No grid interpolation is involved.', 11.2, MUTED)
    label(.045, .75, 'How much the signed error changes', 13.1, bold=True)
    label(.545, .75, 'Total error at the 7 mm gap', 13.1, bold=True)
    left = fig.add_axes([.087, .269, .335, .419])
    right = fig.add_axes([.60, .269, .341, .419])
    for ax in (left, right):
        ax.spines[:].set_visible(False)
        ax.tick_params(colors=MUTED, length=0, pad=7)
        ax.grid(axis='y', color='#cfdddf', lw=.8)
        ax.set_axisbelow(True)
    for gap, color, shape, number in zip(('gap_low', 'nominal', 'gap_high'), (GOLD, TEAL, INK),
                                         ('o', 's', 'D'), (7, 8, 9), strict=True):
        group = sorted((r for r in rows if r['release'] == gap), key=lambda r: float(r['width_mm']))
        x = [float(r['width_mm'])**2 for r in group]
        y = [float(r['averaging_pct']) for r in group]
        left.plot(x, [float(r['quadratic_pct']) for r in group], color=color, lw=1.8)
        left.scatter(x, y, color=color, marker=shape, s=38, zorder=4)
        left.text(.263, y[-1], f'{number} mm', fontsize=10.4, color=color, weight='bold', va='center')
        if number == 7:
            v = [float(r['pct']) for r in group]
            er = [float(r['error_pct']) for r in group]
            right.axhspan(.93, 1., color='#e9f5f2')
            right.axhline(1., color=GOLD, ls='--', lw=1.3)
            right.errorbar(range(4), v, yerr=er, ecolor=INK, capsize=5, fmt='o', color=INK)
            for i, a in enumerate(v):
                right.text(i, a+(.005 if i != 3 else -.0065), f'{a:.4f}%', ha='center', color=INK, fontsize=10.5)
    left.set(xlim=(-.008, .287), ylim=(-.003, .061), yticks=[0., .02, .04, .06],
             xticks=[0., .0625, .125, .1875, .25], xticklabels=['0', '0.0625', '0.125', '0.1875', '0.25'])
    left.set_ylabel('Percentage points', color=MUTED, labelpad=6)
    left.set_xlabel('Square area (mm²)', color=INK, labelpad=10, fontsize=11.3)
    right.set(xlim=(-.46, 3.46), ylim=(.928, 1.006), yticks=[.94, .96, .98, 1.],
              yticklabels=['0.94%', '0.96%', '0.98%', '1%'], xticks=range(4),
              xticklabels=['Point', '0.125', '0.25', '0.5'])
    right.set_xlabel('Square width (mm)', color=INK, labelpad=10, fontsize=11.3)
    label(.045, .102, 'The lines predict the leading change, proportional to area. Symbols show '
          'the full average. The 7 mm results include', 10.7, MUTED)
    label(.045, .049, 'numerical error bars. Even the top of the last bar stays below 1%, with '
          'just 0.00606 percentage points to spare.', 10.7, MUTED)
    fig.savefig(destination, dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
