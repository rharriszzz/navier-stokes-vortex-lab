"""Show all nine signed bounds and the remaining margin for corrected square readings."""
import argparse
import csv
import math
from pathlib import Path

import matplotlib.pyplot as plt

from .plot_ring_map import INK, MUTED, TEAL, GOLD, RED

GROUPS = (('nominal', 'Nominal calibration'), ('gamma_low', 'Circulation −10%'),
          ('gamma_high', 'Circulation +10%'), ('core_low', 'Core 1.8 mm'),
          ('core_high', 'Core 2.2 mm'), ('tilt_low', 'Tilt 25°'), ('tilt_high', 'Tilt 35°'),
          ('gap_high', 'Gap 9 mm'), ('gap_low', 'Gap 7 mm'))


def plot(folder: Path, destination: Path):
    with (folder/'comparison.csv').open() as f:
        rows = {r['release']: r for r in csv.DictReader(f)}
    if set(rows) != {k for k, _ in GROUPS}:
        raise ValueError('release inventory')
    fig = plt.figure(figsize=(12.2, 7.45))

    def label(x, y, text, size=11, color=INK, bold=False, ha='left'):
        fig.text(x, y, text, ha=ha, va='center', color=color, fontsize=size,
                 weight='bold' if bold else 'normal')

    label(.046, .941, 'Changing the gap leaves the least room for error', 20, bold=True)
    label(.046, .873, 'The grid can start anywhere. Each reading covers a square from a point up to '
          '0.5 mm wide, with the same known width throughout.', 11.25, MUTED)
    label(.046, .785, 'Modeled release', 11.7, bold=True)
    label(.494, .785, 'Error in the estimate of slowing', 11.7, bold=True, ha='center')
    label(.886, .785, 'Room inside 1%', 11.7, bold=True, ha='center')
    y0, dy = .246, .504
    ax = fig.add_axes([.236, y0, .52, dy])
    ax.set(xlim=(-1.05, 1.05), ylim=(-.5, 8.5), yticks=[], xticks=[-1., -.5, 0, .5, 1.],
           xticklabels=['−1%', '−0.5%', '0', '+0.5%', '+1%'])
    ax.axvspan(-1., 1., color='#edf6f3')
    ax.axhspan(7.5, 8.5, color='#e9eff4')
    for v in (-1., 1.):
        ax.axvline(v, color=RED, lw=1.1, ls='--')
    for v in (-.5, 0, .5):
        ax.axvline(v, color='#9db7b7' if v == 0 else '#d3e5e3', lw=1)
    for h in (1.5, 3.5, 5.5, 7.5):
        ax.axhline(h, color='white', lw=2.2)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=7, labelcolor=MUTED, labelsize=10.6)
    for i, (g, name) in enumerate(GROUPS):
        r = rows[g]
        y = 8-i
        mark = y0+(y+.5)*dy/9
        lo, hi = float(r['low_lower']), float(r['high_upper'])
        margin = math.floor(1e5*float(r['low_margin']))/1e5
        color = GOLD if i >= 7 else (INK if i == 0 else TEAL)
        label(.046, mark, name, 11.2, GOLD if i >= 7 else INK, i >= 7)
        label(.886, mark, f'{margin:.5f} points', 11.1, color, True, 'center')
        ax.plot([lo, hi], [y, y], lw=10, color=color, solid_capstyle='butt')
        ax.scatter(float(r['base']), y, s=40, facecolor='white', edgecolor=INK, lw=1, zorder=4)
    label(.046, .138, 'Bars include every translation and width, plus numerical sensitivity. '
          'White circles show the ideal velocity map with the same calibration.', 10.6, MUTED)
    label(.046, .074, 'At 7 mm the method overestimates the slowing. At 9 mm it underestimates it.',
          12, GOLD, True)
    fig.savefig(destination, dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
