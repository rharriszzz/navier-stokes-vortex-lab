"""Enclosures for every aligned grid translation beside the exact-map errors."""
import argparse
import csv
from math import ceil
from pathlib import Path

import matplotlib.pyplot as plt

from .plot_ring_map import INK, MUTED, TEAL, GOLD

NAMES = dict(nominal='Nominal', gamma_low='Circulation −10%', gamma_high='Circulation +10%',
             core_low='Core 1.8 mm', core_high='Core 2.2 mm', gap_low='Gap 7 mm',
             gap_high='Gap 9 mm', tilt_low='Tilt 25°', tilt_high='Tilt 35°')


def plot(folder: Path, destination: Path):
    with (folder/'comparison.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    if tuple(r['release'] for r in rows) != tuple(NAMES):
        raise ValueError('unexpected releases')
    fig = plt.figure(figsize=(11.6, 7.2))

    def label(x, y, s, size=11, color=INK, bold=False, ha='left'):
        fig.text(x, y, s, fontsize=size, color=color, weight='bold' if bold else 'normal',
                 ha=ha, va='center')

    label(.045, .93, 'Gap changes leave the least room for measurement error', 18.2, bold=True)
    label(.045, .858, 'Each bar covers all translations of one aligned 0.5 mm grid. The dot shows '
          'the estimate with a perfect velocity map.', 11.2, MUTED)
    bottom, height = .246, .517
    ax = fig.add_axes([.226, bottom, .556, height])
    ax.axvspan(-1., 1., color='#edf6f4')
    for x in [-1., -.5, 0., .5, 1.]:
        ax.axvline(x, color='#90a8a9' if not x % 1 else '#cddfdf', ls='--' if abs(x) == 1 else '-',
                   lw=.95)
    label(.046, .794, 'Release', 11.3, INK, True)
    label(.50, .794, 'Error as a share of the partner’s effect (%)', 11.3, INK, True, 'center')
    label(.887, .794, 'Largest bound', 11.3, INK, True, 'center')
    for i, row in enumerate(rows):
        y = 8-i
        pos = bottom+(y+.5)*height/9
        a, b = (float(row[k]) for k in ('low_lower', 'high_upper'))
        color = GOLD if row['release'].startswith('gap_') else TEAL
        label(.046, pos, NAMES[row['release']], 11.8, color, True)
        ax.plot([a, b], [y, y], lw=8., color=color, solid_capstyle='butt')
        ax.scatter(float(row['base']), y, s=27, edgecolor='white', lw=.8, color=INK, zorder=4)
        label(.887, pos, f"{ceil(float(row['high_worst'])*1e5)/1e5:.5f}%", 12, color, True, 'center')
    ax.axhline(7.5, ls=':', lw=1., color='#8da8ae')
    ax.set(ylim=(-.5, 8.5), xlim=(-1.08, 1.08), xticks=[-1, -.5, 0, .5, 1], yticks=[])
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, colors=MUTED, labelsize=10, pad=6)
    label(.226, .168, 'Underestimates slowing', 10.4, MUTED)
    label(.782, .168, 'Overestimates slowing', 10.4, MUTED, ha='right')
    label(.045, .097, 'Shading marks the 1% target. Bounds include numerical sensitivity. The '
          'nominal release supplied the calibration.', 10.9)
    label(.045, .049, 'Each other row changes one property. The calculation uses exact point velocities '
          'and known half-circulation outlines.', 10.8, MUTED)
    fig.savefig(destination, dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
