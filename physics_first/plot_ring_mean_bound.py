"""An exact example of centering and the budget it frees at three gaps."""
import argparse
import csv
import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from .plot_ring_map import INK, MUTED, TEAL, GOLD


def plot(folder: Path, destination: Path):
    with (folder/'comparison.csv').open() as f:
        rows = list(csv.DictReader(f))
    with (folder/'modes.csv').open() as f:
        ref = list(csv.DictReader(f))[4]
    middle = float(ref['center'])
    fig = plt.figure(figsize=(11.7, 6.4))

    def label(x, y, s, size=11, color=INK, bold=False):
        fig.text(x, y, s, fontsize=size, color=color, weight='bold' if bold else 'normal', va='center')

    label(.046, .925, 'A tighter limit on how much the two directions can interact', 18.6, bold=True)
    label(.046, .844, 'The calculation allows any translation of the 0.5 mm grid and any common '
          'square width from a point to 0.5 mm.', 11.3, MUTED)
    label(.046, .737, 'Example from the first affected polynomial', 12.7, bold=True)
    label(.548, .737, 'Allowance for the remaining interaction', 12.7, bold=True)
    left = fig.add_axes([.105, .283, .335, .383])
    right = fig.add_axes([.611, .283, .323, .383])
    t = np.linspace(0, 1, 201)
    for ratio, name, color in ((0., 'Point', INK), (.5, '0.25 mm', '#817086'), (1., '0.5 mm', GOLD)):
        m = 8/2.5**4*(-(t+1)*t*(1-t)*(2-t)+ratio**2/24*(12*t*t-12*t-2)
                      +ratio**4*(1/80-1/24))
        left.plot(t, m, color=color, lw=2.1, label=name)
    left.axhline(middle, color=TEAL, lw=1.7, ls='--')
    left.text(.5, middle+.009, 'Midpoint', color=TEAL, ha='center', fontsize=10, weight='bold')
    left.set(xlim=(0, 1), ylim=(-.174, .009), xticks=[0, .25, .5, .75, 1],
             yticks=[0, -.04, -.08, -.12, -.16])
    left.set_xlabel('Fractional position in a cell', color=INK, labelpad=9, fontsize=10.7)
    left.legend(frameon=False, ncol=3, fontsize=9.3, loc='upper center', bbox_to_anchor=(.5, -.254))
    for i, r in enumerate(rows):
        y = 2-i
        old, new = float(r['high_zero']), float(r['high_mixed'])
        right.barh(y, old, height=.35, color='#dfc8ae')
        right.barh(y, new, height=.35, color=TEAL)
        right.text(new+.00035, y+.257, f'{math.ceil(new*1e5)/1e5:.5f}', color=TEAL, fontsize=10, weight='bold')
    right.set(yticks=[2, 1, 0], yticklabels=['7 mm', '8 mm', '9 mm'], xlim=(0., .021),
              ylim=(-.5, 2.55), xticks=[0., .005, .01, .015, .020])
    right.set_xlabel('Percentage points of the partner effect', color=INK, labelpad=9, fontsize=10.7)
    for ax in (left, right):
        ax.spines[:].set_visible(False)
        ax.tick_params(labelsize=9.8, colors=MUTED, length=0, pad=6)
        ax.set_axisbelow(True)
        ax.grid(axis='y' if ax is left else 'x', color='#d2e1e3', lw=.8)
    label(.050, .088, 'Left shows a dimensionless error. Using the midpoint moves part of the '
          'interaction into the individual axis terms.', 10.6, MUTED)
    label(.050, .042, 'The total bar shows the original allowance. Green is the new allowance. '
          'Both include numerical sensitivity.', 10.6, MUTED)
    fig.savefig(destination, dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
