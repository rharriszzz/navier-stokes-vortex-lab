"""Show what changes when only the crossing arcs pay a seam charge."""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from .plot_ring_map import GOLD, INK, MUTED, TEAL


def plot(folder: Path, destination: Path):
    def read(name):
        with (folder/(name+'.csv')).open() as stream:
            return list(csv.DictReader(stream))

    rows = read('comparison')
    x = np.array([float(r['assumed_mm']) for r in rows])
    fig = plt.figure(figsize=(11.2, 6.5))

    def label(x, y, text, color=INK, size=11, bold=False):
        fig.text(x, y, text, fontsize=size, color=color, weight='bold' if bold else 'normal',
                 va='center')

    label(.05, .942, 'A smaller allowance for motion between samples', size=19, bold=True)
    label(.05, .878, 'Grid spacing and square width are both 0.500 mm. '
          'The vortex rings start 7 mm apart.', MUTED)
    label(.05, .786, 'Where a cell changes', size=12.2, bold=True)
    label(.424, .786, 'Margin after the strict uncertainty test', size=12.2, bold=True)
    # A schematic strip enlarged for legibility. Only the portion within is marked.
    ax = fig.add_axes([.052, .359, .26, .385], aspect='equal')
    ax.set(xlim=(-1.12, 1.14), ylim=(-1.13, 1.13))
    ax.set_axis_off()
    a = np.linspace(0, 2*np.pi, 512)
    ax.axvspan(.79, 1.04, color='#f8e5cb')
    for t in [.79, 1.04]:
        ax.axvline(t, color=GOLD, lw=1.1, ls='--')
    ax.plot(np.cos(a), np.sin(a), color=INK, lw=2.5)
    t = np.arccos(.79)
    b = np.linspace(-t, t, 96)
    ax.plot(np.cos(b), np.sin(b), color=GOLD, lw=5, solid_capstyle='round')
    ax.annotate('Crossing\narc', xy=(.94, 0), xytext=(-.18, 0), va='center', ha='center',
                color=GOLD, weight='bold', arrowprops=dict(arrowstyle='->', color=GOLD))
    label(.05, .297, 'Only the arc inside the strip can', size=10.4)
    label(.05, .258, 'cross this grid line as it moves', size=10.4)
    label(.05, .219, 'between two sampled positions.', size=10.4)
    label(.05, .166, 'Strip enlarged for clarity.', MUTED, 9.2)

    ax = fig.add_axes([.452, .258, .477, .472])
    ax.set(xlim=(.405, .46), ylim=(-.0065, .0049))
    ax.axhspan(0., .005, color='#ebf6f2')
    ax.axhline(0., color=MUTED, lw=1.)
    ax.spines[:].set_visible(False)
    ax.set_xticks([.41, .42, .43, .44, .45, .46])
    ticks = np.arange(-6, 5, 2)/1000
    ax.set_yticks(ticks, labels=[f'{v:+.3f}' if v else '0' for v in ticks])
    ax.tick_params(length=0, pad=6, labelsize=10, labelcolor=MUTED)
    ax.grid(axis='y', lw=.65, color='#dae5e7')
    ax.set_axisbelow(True)
    for key, status, color in [('old', 'previous', '#647898'), ('new', 'current', TEAL)]:
        margin, low, high = [np.array([float(r[f+key]) for r in rows])
                             for f in ('', 'low_', 'high_')]
        slack = margin-4*np.maximum(margin-low, high-margin)
        x0 = x[next(i for i, r in enumerate(rows) if r[status] == 'sufficient')]
        ax.plot(x, slack, color=color, lw=2.5)
        ax.scatter([x0], [slack[round(x0*1000)]], s=44, color=color, zorder=4)
        dx = -.001 if key == 'new' else .001
        ax.text(x0+dx, .00055 if key == 'new' else -.0008, f'{x0:.3f} mm',
                color=color, ha='right' if dx < 0 else 'left', weight='bold', fontsize=10.2)
    ax.text(.406, .00356, 'Above zero covers every position', fontsize=10.4, color=TEAL)
    ax.text(.418, -.002, 'Using both ends', fontsize=10.1, color=TEAL, rotation=22,
            ha='center', va='bottom', rotation_mode='anchor')
    ax.text(.420, -.00445, 'Nearest sample', fontsize=10.1, color='#647898', rotation=22,
            ha='center', va='top', rotation_mode='anchor')
    ax.set_xlabel('Assumed width of the averaging square (mm)', labelpad=9, color=INK)
    ax.set_ylabel('Percentage points', labelpad=10, color=INK)
    label(.05, .06, 'Dots mark the first sufficient widths in steps of 0.001 mm. '
          'A value below zero leaves this test inconclusive.', MUTED, 10.3)
    fig.savefig(destination, dpi=150, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.directory, args.destination)
