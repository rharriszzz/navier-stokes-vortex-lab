"""Plot the signed weights and ten inclusive velocity allowances from the R379 archive."""
import argparse
import csv
from fractions import Fraction
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from .plot_ring_map import INK, MUTED, RED, TEAL


def plot(folder: Path, destination: Path) -> None:
    def table(name):
        with (folder/(name+'.csv')).open() as stream:
            return list(csv.DictReader(stream))

    rows = table('summary')
    if len(rows) != 10 or any(r['outcome'] != 'sufficient' for r in rows):
        raise ValueError('expected ten resolved observations')
    bounds = [float(10**6*Fraction(r['sufficient_mm_s'])) for r in rows]
    index = bounds.index(min(bounds))
    case = rows[index]['case']
    weights = [r for r in table('weights') if r['case'] == case]
    outline = table('outlines')
    fig = plt.figure(figsize=(13.2, 7.7), facecolor='white')

    def label(x, y, text, size=11, color=INK, bold=False, align='left'):
        fig.text(x, y, text, fontsize=size, color=color, ha=align, va='center',
                 weight='bold' if bold else 'normal')

    label(.04, .938, 'At a 9 mm gap, the pattern of velocity errors matters', 21, bold=True)
    label(.04, .877, 'A constant offset cancels around each outline. Errors that vary from node '
          'to node can reinforce each other.', 12, MUTED)
    label(.04, .79, 'How each reading affects the estimate', 13, bold=True)
    label(.04, .742, f'{case.capitalize()} placement   •   0.500 mm grid', 10.5, MUTED)
    for side, name, left, color in [('facing', 'Facing side', .035, TEAL),
                                     ('far', 'Far side', .244, INK)]:
        ax = fig.add_axes([left, .366, .2, .35])
        patch = [r for r in weights if r[side] == 'True']
        path = [r for r in outline if r['side'] == side]
        x, z = np.array([[float(r[c+'_mm']) for c in 'xz'] for r in path]).T
        u, v, a, b = np.array([[float(r[c]) for c in ('x_mm', 'z_mm', 'wx', 'wz')]
                               for r in patch]).T
        ax.plot(x, z, lw=1.3, color='#95acb3', zorder=1)
        ax.scatter(u, v, s=6, color='#b0c3c9', linewidths=0, zorder=2)
        ax.quiver(u, v, a, b, angles='xy', scale_units='xy', scale=1.17, width=.0085,
                  headlength=4.1, headaxislength=3.8, headwidth=3.6, minlength=0.,
                  color=color, zorder=3)
        for data, limits in [(u, ax.set_xlim), (v, ax.set_ylim)]:
            mid = .5*(min(data)+max(data))
            limits(mid-2.78, mid+2.78)
        ax.set_aspect('equal')
        ax.axis('off')
        label(left+.1, .341, name, 11, color, True, 'center')
    label(.04, .275, 'Arrows show the signed weights.', 11, bold=True)
    label(.04, .23, 'An error along an arrow reduces the estimated', 10.8, MUTED)
    label(.04, .193, 'slowing. Longer arrows have more effect.', 10.8, MUTED)

    label(.48, .79, 'Sufficient error bound per component', 13, bold=True)
    label(.48, .731, 'Placement', 10, MUTED, True)
    label(.583, .731, 'Width (mm)', 10, MUTED, True)
    label(.694, .731, 'Velocity error (nm/s)', 10, MUTED, True)
    bottom, height = .203, .503
    ax = fig.add_axes([.694, bottom, .268, height])
    ax.set(xlim=(0, 463), ylim=(-.5, 9.5), yticks=[], xticks=range(0, 401, 100))
    ax.spines[:].set_visible(False)
    ax.tick_params(axis='x', length=0, labelcolor=MUTED, labelsize=10, pad=5)
    ax.grid(axis='x', lw=.8, color='#dbe5e8', zorder=0)
    ax.axvline(min(bounds), color=RED, lw=1, ls=(0, (3, 3)), alpha=.8)
    for i, (row, b) in enumerate(zip(rows, bounds, strict=True)):
        y = 9-i
        position = bottom+height*(y+.5)/10
        if i == 0 or row['case'] != rows[i-1]['case']:
            label(.48, position, row['case'].capitalize(), 10.8, bold=True)
            if i:
                fig.add_artist(plt.Line2D([.48, .959], [position+height/20]*2,
                                          color='#dbe5e8', lw=.8))
        width = row['width_mm']
        label(.583, position, {'0.0': 'Point', '0.5': '0.500'}.get(width, width),
              10.8, MUTED)
        color = RED if i == index else TEAL
        ax.plot([0, b], [y, y], color=color, lw=2.5, solid_capstyle='round', zorder=2)
        ax.scatter(b, y, s=40, linewidth=.9, color=color, edgecolor='white', zorder=3)
        ax.text(b+12, y, f'{b:.2f}', va='center', ha='left', color=color,
                weight='bold' if i == index else 'normal', fontsize=10.5,
                bbox=dict(facecolor='white', edgecolor='none', pad=.7))
    fig.add_artist(plt.Line2D([.04, .96], [.128]*2, color='#abbec4', lw=1))
    label(.04, .081, f'{min(bounds):.2f} nm/s', 15, RED, True)
    label(.176, .081, 'suffices for all ten estimates to stay within 1% of the initial slowing '
          'on these known outlines.', 11.5, INK)
    fig.savefig(destination, dpi=156, metadata={'Software': 'navier-stokes-vortex-lab'})
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
