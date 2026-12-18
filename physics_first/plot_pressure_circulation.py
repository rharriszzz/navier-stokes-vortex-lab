"""Map R310 sign reversals on the same squares from the archived measurements."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
import numpy as np

from .plot_elliptic_circulation import INK, MUTED

STYLES = (('original', 'Original loop'), ('reconstructed', 'Reconstruct the total'),
          ('separated', 'Separate pressure first'))
COLORS = ['#E1EAF0', '#79B8B1', '#C63C14']


def signed(value):
    return f'{value:+.5f}'.replace('-', '−')


def plot(source: Path, output: Path) -> None:
    report = json.loads((source/'mixtures.json').read_text())
    if report['stop'] != 'static comparison complete':
        raise ValueError('incomplete comparison')
    n, ratio, sign = report['map_case']
    grid = next(g for g in report['grids'] if g['n'] == n)
    row = next(c for c in grid['cases'] if (c['ratio'], c['sign']) == (ratio, sign))
    methods = row['methods']
    point = methods['original']['example']
    i, j = point['i'], point['j']
    fig = plt.figure(figsize=(12, 7), facecolor='white')
    fig.text(.047, .917, 'Where does the grid reverse the circulation rate?',
             size=20, weight='bold', color=INK)
    fig.text(.048, .859, f'Pressure acceleration is {ratio:,} times the rotational acceleration'
             f' in RMS.   /   Same {n*n:,} squares in each map.', size=12, color=MUTED)
    fig.legend(handles=[Patch(color=c, label=l) for c, l in zip(COLORS, (
        'Correct negative', 'Correct positive', 'Wrong sign'))], ncol=3, frameon=False,
        fontsize=11.5, loc='upper left', bbox_to_anchor=(.038, .832), labelcolor=INK)
    with np.load(source/'signs.npz') as data:
        true = data['true']
        for col, (key, name) in enumerate(STYLES):
            values = data[key]
            wrong = values*true < 0
            if (wrong.shape != (n, n) or wrong.sum() != methods[key]['wrong']
                    or (values*true == 0).any() or np.sign(point[key]) != values[j, i]
                    or np.sign(point['true']) != true[j, i]):
                raise ValueError('archived signs disagree with example or counts')
            left = .048+col*.316
            ax = fig.add_axes([left, .210, .27, .27*12/7])
            ax.imshow(np.where(wrong, 2, values > 0), origin='lower', interpolation='nearest',
                      cmap=ListedColormap(COLORS), vmin=0, vmax=2)
            ax.set_axis_off()
            ax.set_title(name, loc='left', pad=11, color=INK, weight='bold', size=13)
            for color, width in [('white', 3.6), (INK, 1.9)]:
                ax.scatter(i, j, s=180, facecolors='none', edgecolors=color, lw=width)
            fig.text(left, .157, f"{methods[key]['wrong']:,} wrong", weight='bold', color=INK, size=14)
            fig.text(left, .103, f'Circled square   {signed(point[key])}', color=MUTED, size=11.5)
    fig.text(.048, .031, f"The exact circulation rate per area in the circled square is {signed(point['true'])}."
             '   All quantities are dimensionless.', color=INK, size=11.5)
    fig.savefig(output, dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.source, args.output)
