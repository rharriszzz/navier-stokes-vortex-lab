"""Plot the R375 all-position limits and independent readings, in percent of slowing."""
import argparse
import csv
from math import ceil
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np

from .plot_ring_map import GOLD, INK, MUTED, RED, TEAL

BLUE = '#375e87'
BAND = '#e3edf6'
GRID = '#d4dfe5'


def plot(folder: Path, destination: Path):
    def read(name):
        with (folder/(name+'.csv')).open() as stream:
            return list(csv.DictReader(stream))

    row, = read('summary')
    direct = read('comparison')
    if (len(direct) != 10 or any(r['decision'] != 'pass' for r in direct)
            or row['enclosure'] != 'inconclusive' or float(row['high_all']) >= 0):
        raise ValueError('R375 interpretation changed')
    # All signed errors are negative. Show the shortfall as a positive percentage.
    w = np.linspace(0., .5, 501)
    t = 1-(w/.5)**2
    bottom = -float(row['high_square_upper'])+t*float(row['low_d'])
    top = -float(row['low_square_lower'])+t*float(row['high_e'])
    if abs(top.max()+float(row['low_all'])) > 1e-14 or abs(bottom.min()+float(row['high_all'])) > 1e-14:
        raise ValueError('envelope mismatch')
    worst = min(direct, key=lambda r: float(r['low_measured']))
    if float(worst['width_mm']) != 0.:
        raise ValueError('point-width detail changed')

    fig = plt.figure(figsize=(12, 6.9), facecolor='white')

    def label(x, y, text, size=10.5, color=INK, bold=False, align='left'):
        fig.text(x, y, text, color=color, size=size, ha=align, va='center',
                 weight='bold' if bold else 'normal')

    def style(ax):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=6, labelsize=10, colors=MUTED)
        ax.set_axisbelow(True)

    def intervals(ax, value, location, lower, higher, color, horizontal=False):
        delta = np.array([np.atleast_1d(value-lower), np.atleast_1d(higher-value)])
        args = dict(xerr=delta) if horizontal else dict(yerr=delta)
        coords = (value, location) if horizontal else (location, value)
        ax.errorbar(*coords, **args, fmt='o', capsize=3.2, color=color, ms=5 if horizontal else 2.5,
                    elinewidth=1.8 if horizontal else 1.2, capthick=1.1, zorder=4)

    label(.047, .94, 'All ten checks pass at 9 mm. The bound crosses 1%.', 19, bold=True)
    label(.047, .873, 'With a fixed 0.500 mm correction, the velocity map underestimates how much '
          'the second ring slows the first ring’s spreading.', 10.8, MUTED)
    label(.047, .785, 'Underestimate (% of the slowing)', 12.3, bold=True)
    ax = fig.add_axes([.111, .276, .435, .444])
    style(ax)
    ax.set(xlim=(-.018, .518), ylim=(.795, 1.026))
    ax.set_xticks(np.arange(6)/10, labels=['0', '0.1', '0.2', '0.3', '0.4', '0.5'])
    ax.set_yticks(np.arange(80, 101, 5)/100)
    ax.yaxis.set_major_formatter(mtick.FormatStrFormatter('%.2f%%'))
    ax.grid(axis='y', color=GRID, lw=.8)
    ax.set_xlabel('Actual square width (mm)', color=INK, fontsize=10.4, labelpad=8)
    ax.fill_between(w, bottom, top, color=BAND)
    ax.plot(w, top, color=BLUE, lw=2)
    ax.plot(w, bottom, color=BLUE, lw=1.4)
    ax.axhline(1., ls=(0, (5, 3)), lw=1.4, color=RED)
    ax.text(.505, 1.008, '1% limit', ha='right', color=RED, size=10)
    ax.text(.238, .903, 'Range covering every\ngrid position', ha='center', va='center',
            color=BLUE, size=11, weight='bold', linespacing=1.35)
    for r in direct:
        intervals(ax, -float(r['measured']), float(r['width_mm']),
                  -float(r['high_measured']), -float(r['low_measured']), TEAL)
    ax.annotate('Direct checks', xy=(0., -float(worst['measured'])), xytext=(.075, .966),
                color=TEAL, size=10.3, weight='bold',
                arrowprops=dict(arrowstyle='-', lw=1, color=TEAL, shrinkB=5))

    label(.602, .785, 'Point readings leave the least room', 12.3, bold=True)
    detail = fig.add_axes([.606, .34, .34, .345])
    style(detail)
    detail.set(xlim=(.969, 1.009), ylim=(0., 2.3))
    detail.set_yticks([])
    detail.set_xticks([.97, .98, .99, 1.])
    detail.xaxis.set_major_formatter(mtick.FormatStrFormatter('%.2f%%'))
    detail.grid(axis='x', color=GRID, lw=.7)
    detail.axvline(1., color=RED, ls=(0, (5, 3)), lw=1.4)
    for v, key, y, title, color in [(worst, 'measured', 1.64, 'Largest direct check', TEAL),
                                   (row, 'point_lower', .49, 'Bound for every position', BLUE)]:
        a, lo, hi = [-float(v[p+key]) for p in ('', 'high_', 'low_')]
        intervals(detail, a, y, lo, hi, color, True)
        box = dict(facecolor='white', edgecolor='none', pad=2)
        detail.text(.969, y+.4, title, color=color, size=10.6, weight='bold', va='center', bbox=box)
        detail.text(1.009, y+.4, f'{ceil(hi*1e5)/1e5:.5f}%', color=color, ha='right',
                    size=10.7, weight='bold', va='center', bbox=box)
    label(.602, .232, 'The numbers show the upper ends of the bars.', 10, MUTED)
    label(.602, .178, 'The 1% test remains inconclusive.', 11, GOLD, True)
    label(.047, .101, 'Bars show numerical sensitivity. Two pairs of checks nearly coincide, '
          'one pair at each end of the width range.', 10.2, MUTED)
    label(.047, .051, 'Zero width means point samples. Both outlines are known at release '
          'and share the same aligned grid with 0.500 mm spacing.', 10.2, MUTED)
    fig.savefig(destination, dpi=150, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.directory, args.destination)
