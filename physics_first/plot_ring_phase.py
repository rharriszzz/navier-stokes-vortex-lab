"""How 64 shared grid translations change the estimated effect at each gap."""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np

from .plot_ring_map import INK, MUTED, TEAL


def plot(folder: Path, destination: Path):
    with (folder/'comparison.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != 192 or any(r['decision'] != 'pass' for r in rows):
        raise ValueError('unexpected phase inventory')
    fig = plt.figure(figsize=(12., 7.25))
    def label(x, y, title, size=11, color=INK, bold=False, ha='left'):
        fig.text(x, y, title, va='center', ha=ha, fontsize=size, color=color,
                 weight='bold' if bold else 'normal')
    label(.045, .934, 'All 180 new grid placements passed the 1% test', 20, bold=True)
    label(.045, .867, 'Color shows how much sampling changes the ideal estimate, in percentage points. '
          'The rings mark the original four placements.', 11.1, MUTED)
    palette = LinearSegmentedColormap.from_list('sampling', ['#134877', '#60abc2', '#f5f5ef',
                                                              '#f4b967', '#972d24'])
    for j, key in enumerate(('gap_low', 'nominal', 'gap_high')):
        group = [r for r in rows if r['release'] == key]
        z = np.full((8, 8), np.nan)
        positions = []
        for row in group:
            x, y = [int(float(row['phase_'+a])*8) for a in ('x', 'z')]
            z[y, x] = float(row['change_pct'])
            if row['subset'] == 'repeat':
                positions.append((x, y))
        if not np.isfinite(z).all() or len(positions) != 4:
            raise ValueError(key)
        left = .076+.309*j
        width = .258
        ax = fig.add_axes([left, .346, width, width*12/7.25])
        label(left+width/2, .805, f'{7+j} mm gap', 13.7, bold=True, ha='center')
        im = ax.imshow(z, origin='lower', cmap=palette, vmin=-.05, vmax=.05, interpolation='nearest')
        ax.set_xticks(range(8))
        ax.set_yticks(range(8))
        ax.tick_params(length=0, labelsize=9.8, labelcolor=MUTED)
        if j == 0:
            ax.set_ylabel('z shift in eighths of a cell', fontsize=10.4, color=MUTED, labelpad=9)
        ax.set_xlabel('x shift in eighths of a cell', fontsize=10.4, color=MUTED, labelpad=6)
        ax.set_xticks(np.arange(9)-.5, minor=True)
        ax.set_yticks(np.arange(9)-.5, minor=True)
        ax.tick_params(which='minor', length=0)
        ax.grid(which='minor', color='white', lw=1.1)
        ax.spines[:].set_visible(False)
        for c, size in [('white', 190), (INK, 140)]:
            ax.scatter(*zip(*positions), facecolor='none', edgecolor=c, linewidth=1.7, s=size)
        worst = max(float(r['high_abs_pct']) for r in group)
        label(left+width/2, .231, f'Largest total error ≤ {np.ceil(1000*worst)/1000:.3f}%',
              11.3, TEAL, True, 'center')
    cax = fig.add_axes([.295, .138, .41, .024])
    scale = fig.colorbar(im, cax=cax, orientation='horizontal')
    scale.set_ticks([-.05, -.025, 0, .025, .05], labels=['−0.05', '−0.025', '0', '+0.025', '+0.05'])
    scale.outline.set_visible(False)
    scale.ax.tick_params(length=0, labelsize=9.8, labelcolor=MUTED, pad=5)
    label(.278, .149, 'Less estimated slowing', 11, '#134877', True, 'right')
    label(.722, .149, 'More estimated slowing', 11, '#972d24', True)
    label(.5, .044, 'Each step moves the 0.5 mm grid by 0.0625 mm. Colors show central values. '
          'Total errors include numerical sensitivity.', 10.6, MUTED, ha='center')
    fig.savefig(destination, dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
