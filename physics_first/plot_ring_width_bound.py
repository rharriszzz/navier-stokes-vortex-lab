"""Compare the two enclosures for the same grid reconstruction."""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from .plot_ring_map import GOLD, INK, MUTED, TEAL


def plot(folder: Path, destination: Path):
    with (folder/'comparison.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    x = np.linspace(0., .5, 1001)
    mu = 4*x*x
    b = np.stack(((1-mu)**2, 2*mu*(1-mu), mu**2), axis=1)
    original, centered = [b @ [float(r['high_'+k]) for r in rows]
                          for k in ('uncentered', 'mixed')]
    fig = plt.figure(figsize=(11.4, 6.6))

    def label(x, y, text, color=INK, size=11, bold=False):
        fig.text(x, y, text, fontsize=size, color=color, weight='bold' if bold else 'normal',
                 va='center')

    label(.06, .935, 'How much error needs both grid shifts at once?', size=19, bold=True)
    label(.06, .876, 'Two bounds for the same reconstruction at a 7 mm gap. Every reading '
          'averages a square 0.500 mm wide.', MUTED)
    label(.06, .783, 'Upper allowance in percentage points of the partner’s effect', size=11.8, bold=True)
    ax = fig.add_axes([.145, .286, .75, .445])
    ax.set(yscale='log', ylim=(.0018, .21), xlim=(0., .5))
    ax.set_xticks(np.arange(6)/10)
    ax.set_yticks([.002, .005, .01, .02, .05, .1, .2],
                  labels=['0.002', '0.005', '0.010', '0.020', '0.050', '0.100', '0.200'])
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, which='both', labelsize=10.5, labelcolor=MUTED, pad=7)
    ax.grid(axis='y', lw=.8, color='#dce4e8')
    for y, color, name, pos in [(original, GOLD, 'Before separating the constant part', (.028, .065)),
                                (centered, TEAL, 'After separating the constant part', (.028, .0043))]:
        ax.plot(x, y, color=color, lw=2.5)
        ax.text(*pos, name, color=color, fontsize=11, weight='bold')
        ax.scatter([0, .5], [y[0], y[-1]], color=color, zorder=4, clip_on=False)
        ax.text(.509, y[-1], f'{np.ceil(1e5*y[-1])/1e5:.5f}', color=color, weight='bold',
                va='center', fontsize=10.5)
    ax.set_xlabel('Assumed square width (mm)', labelpad=8, color=INK, fontsize=11.5)
    label(.06, .118, 'The vertical scale is logarithmic. The smaller bound includes numerical '
          'sensitivity and the spatial approximation.', MUTED, 10.4)
    label(.06, .065, 'The constant part and both individual directions still count toward the 1% test.',
          INK, 11, True)
    fig.savefig(destination, facecolor='white', dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.directory, args.destination)
