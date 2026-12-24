"""Plot certified rectangles of true and assumed widths without extrapolating past them."""
import argparse
import csv
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from .plot_ring_map import GOLD, INK, MUTED, TEAL


def plot(folder: Path, destination: Path):
    def read(name):
        with (folder/(name+'.csv')).open() as stream:
            return list(csv.DictReader(stream))

    conditions = read('conditions')
    summaries = read('summary')
    fig = plt.figure(figsize=(11., 6.55))

    def label(x, y, text, color=INK, size=11, bold=False):
        fig.text(x, y, text, fontsize=size, color=color, weight='bold' if bold else 'normal',
                 va='center')

    label(.055, .939, 'How much uncertainty in the true width can we cover?', size=18.1, bold=True)
    label(.055, .872, 'Two rings with a 7 mm gap, a 0.500 mm grid and square averages '
          'of unknown width. All grid positions count.', MUTED, 10.7)
    label(.055, .786, 'Remaining margin after allowing for both widths and numerical sensitivity',
          size=12.1, bold=True)
    ax = fig.add_axes([.136, .294, .57, .443])
    ax.set(xlim=(.486, .500), ylim=(-.0145, .0155))
    ax.axhspan(0., .016, color='#e9f6f0')
    ax.axhline(0., color=MUTED, lw=1.)
    ax.set_xticks(np.arange(486, 501, 2)/1000)
    ticks = np.arange(-12, 13, 4)/1000
    ax.set_yticks(ticks, labels=[f'{v:+.3f}' if v else '0' for v in ticks])
    ax.tick_params(length=0, pad=7, labelcolor=MUTED, labelsize=9.8)
    ax.spines[:].set_visible(False)
    ax.grid(axis='y', lw=.7, color='#dbe4e9')
    ax.set_axisbelow(True)
    ax.set_ylabel('Percentage points', color=INK, labelpad=9)
    ax.set_xlabel('Smallest possible true width (mm)', color=INK, labelpad=9)
    ax.text(.4863, .01315, 'Above zero is sufficient', fontsize=10.5, color=TEAL)
    x = np.linspace(.486, .5, 351)
    label(.741, .693, 'Assumed width', INK, 11, True)
    for j, (a, color) in enumerate([(.5, TEAL), (.475, '#586f96'), (.45, GOLD)]):
        lines = [r for r in conditions if float(r['assumed_min_mm']) == a]
        def curve(v):
            return np.min([float(F(r['intercept']))+min(0., float(F(r['slope'])))*(1.-4*v*v)
                           for r in lines], axis=0)
        start = next(float(r['first_true_mm']) for r in summaries if float(r['assumed_min_mm']) == a)
        ax.plot(x, curve(x), color=color, lw=2.4)
        ax.scatter([start], [curve(start)], color=color, s=45, zorder=3)
        y = .609-j*.127
        text = f'{a:.3f} mm' if a == .5 else f'{a:.3f}–0.500 mm'
        label(.741, y, text, color, 10.7, True)
        label(.741, y-.047, f'True width ≥ {start:.3f} mm', MUTED, 9.8)
    label(.055, .129, 'Each dot marks the first sufficient step of 0.001 mm. '
          'Both widths can extend independently up to 0.500 mm.', MUTED, 10.3)
    label(.055, .072, 'A negative margin means this bound cannot decide. '
          'None of the lines gives a required instrument accuracy.', MUTED, 10.3)
    fig.savefig(destination, dpi=150, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.directory, args.destination)
