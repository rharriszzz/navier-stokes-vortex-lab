"""Show the three fixed-site decisions and magnify the two closest boundaries."""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np

from .plot_ring_map import GOLD, INK, MUTED, RED, TEAL

BLUE = '#356da1'
AMBER = '#edbc61'


def plot(folder: Path, destination: Path):
    def read(name):
        with (folder/(name+'.csv')).open() as stream:
            return list(csv.DictReader(stream))

    roots = {(r['site'], r['boundary']): float(r['upper_mm']) for r in read('crossings')
             if r['boundary']}
    data = read('decisions')
    fig = plt.figure(figsize=(11.5, 7.6))

    def label(x, y, text, color=INK, size=11, bold=False):
        fig.text(x, y, text, fontsize=size, color=color, weight='bold' if bold else 'normal',
                 va='center')

    label(.055, .945, 'A 0.380 mm assumption works at two of three grid positions', size=18, bold=True)
    label(.055, .89, 'Each velocity reading averages a 0.500 mm square. The grid spacing is also '
          '0.500 mm. The ring gap is 7 mm.', MUTED)
    label(.055, .811, 'Assumed width used to reconstruct velocity', size=12, bold=True)
    ax = fig.add_axes([.23, .595, .70, .164])
    colors = dict(Miss=RED, Undecided=AMBER, Pass=TEAL)
    ax.legend(handles=[Patch(color=c, label=k) for k, c in colors.items()], loc='center right',
              bbox_to_anchor=(1.02, 1.31), frameon=False, ncol=3, labelcolor=INK, fontsize=10.5,
              columnspacing=1.5, handlelength=1.35)
    positions = ('lower', 'original', 'upper')
    for i, site in enumerate(positions):
        cuts = [0., roots.get((site, 'miss'), 0.), roots.get((site, 'pass'), 0.), .5]
        for a, b, c in zip(cuts, cuts[1:], colors.values()):
            ax.barh(i, b-a, left=a, height=.65, color=c, lw=0)
    ax.set(xlim=(0., .5), ylim=(2.5, -.5))
    ax.set_yticks(range(3), labels=['Lower prediction', 'Original position', 'Upper prediction'])
    ax.set_xticks(np.arange(6)/10, labels=['0', '0.1', '0.2', '0.3', '0.4', '0.5 mm'])
    ax.axvline(.38, color='white', lw=3)
    ax.axvline(.38, color=INK, lw=1.25, ls='--')
    ax.text(.38, -.52, '0.380', color=INK, fontsize=10, ha='center', va='bottom')
    ax.tick_params(length=0, labelcolor=INK, labelsize=10.5, pad=9)
    ax.spines[:].set_visible(False)

    label(.055, .482, 'How much room remains after allowing for numerical uncertainty?',
          size=12, bold=True)
    label(.055, .436, 'The two close calls, in percentage points of the partner’s effect. '
          'Only values above zero pass.', MUTED, 10.5)
    ax = fig.add_axes([.158, .163, .772, .232])
    ax.set(xlim=(.375, .387), ylim=(-.0011, .00132))
    ax.set_xticks([.375, .378, .38, .382, .385, .387],
                  labels=['0.375', '0.378', '0.380', '0.382', '0.385', '0.387 mm'])
    ax.set_yticks([-.001, -.0005, 0., .0005, .001], labels=['−0.0010', '−0.0005', '0', '+0.0005', '+0.0010'])
    ax.axhspan(0., .00132, color='#e9f6f2')
    ax.axhspan(-.0011, 0., color='#fff5e3')
    ax.axhline(0., color=MUTED, lw=1.)
    for x in [.38, .382]:
        ax.axvline(x, color=MUTED, lw=.9, ls='--', alpha=.75)
    for site, name, color, dy in [('original', 'Original', BLUE, .00045),
                                   ('upper', 'Upper prediction', INK, -.00023)]:
        points = {float(r['assumed_mm']): float(r['pass_slack']) for r in data if r['site'] == site}
        x = np.array(list(points))
        ax.plot(x, list(points.values()), color=color, lw=2)
        ax.scatter([.38, .382], [points[.38], points[.382]], edgecolor=color,
                   facecolor='white', zorder=4, lw=1.6, s=44)
        ax.text(.384, points[.384]+dy, name, color=color, fontsize=10.5, va='center', weight='bold')
    ax.text(.3753, .00095, 'Pass', va='center', fontsize=11, color=TEAL, weight='bold')
    ax.text(.384, -.00073, 'Undecided', va='center', fontsize=11, color=GOLD, weight='bold')
    ax.tick_params(length=0, labelcolor=MUTED, labelsize=10.5, pad=8)
    ax.spines[:].set_visible(False)
    label(.055, .064, 'The three positions first pass together at 0.382 mm in steps of 0.001 mm. '
          'Other grid positions remain open.', INK, 10.8, True)
    fig.savefig(destination, dpi=150, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.directory, args.destination)
