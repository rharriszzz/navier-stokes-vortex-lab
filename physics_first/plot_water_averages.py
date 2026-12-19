"""R325. Signed pressure profiles on a horizontal transect of the wave."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from .plot_isobar_budget import COLD, GRAY, INK, LINE, MID, WARM


def plot(source: Path, output: Path):
    summary = json.loads((source/'controls.json').read_text())['grids'][-1]
    n = summary['n']
    with (source/'phases.csv').open() as stream:
        records = [row for row in csv.DictReader(stream) if int(row['n']) == n]
    if n != 256 or [int(row['phase']) for row in records] != list(range(n)):
        raise ValueError('expected finest transect')

    def field(name):
        y = np.array([float(row[name]) for row in records])
        ref = summary[name]
        if not np.allclose([y.min(), y.max(), np.sqrt(np.mean(y*y))],
                           [ref['minimum'], ref['maximum'], ref['rms']], rtol=1.e-12, atol=0):
            raise ValueError(name)
        return np.r_[y, y[0]]

    x = np.linspace(0, 10, n+1)
    bias, rate, point = map(field, ('bias', 'rate', 'R320_volume'))
    fig = plt.figure(figsize=(12, 7.4), facecolor='white')

    def text(x, y, label, size=11, color=GRAY, weight='normal'):
        fig.text(x, y, label, fontsize=size, color=color, weight=weight)

    text(.046, .922, 'Averaging changes the pressure we infer', 23, INK, 'bold')
    text(.046, .866, 'Water at 101,325 Pa   /   Uniform translation   /   256 × 256 cells   /   Section at y = 0', 12)
    upper = fig.add_axes([.089, .535, .552, .238])
    lower = fig.add_axes([.089, .155, .552, .258])
    for ax in (upper, lower):
        ax.spines[:].set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(color=LINE, lw=.7)
        ax.set_xticks(np.linspace(0, 10, 5))
        ax.set_xlim(0, 10)
        ax.tick_params(length=0, pad=7, colors=GRAY)
        ax.axhline(0, color=GRAY, lw=1.05)
    upper.fill_between(x, bias, 0, color='#dceef6')
    upper.plot(x, bias, color=COLD, lw=2.5)
    upper.set_ylim(1.09*bias.min(), -.05*bias.min())
    upper.set_title('Inferred pressure minus physical pressure  (Pa)', loc='left',
                    pad=14, weight='bold', color=INK)
    upper.set_xticklabels(['22 °C', '20 °C', '18 °C', '20 °C', '22 °C'])
    lower.set_title('Initial rate at a fixed location  (Pa/s)', loc='left',
                    pad=13, weight='bold', color=INK)
    lower.plot(x, point, color=WARM, lw=2.1, ls=(0, (5, 2)))
    lower.plot(x, rate, color=COLD, lw=2.6)
    lower.set_xlabel('Horizontal position  (cm)', color=GRAY, labelpad=8)
    text(.69, .767, 'Physical pressure stays flat', 13, INK, 'bold')
    text(.69, .697, 'The bias peaks where temperature\nchanges fastest across a cell.')
    text(.69, .607, f'−{abs(bias.min()):.2f} Pa', 21, COLD, 'bold')
    text(.69, .56, 'Largest bias from averaging')
    text(.69, .408, 'Two different inputs', 13, INK, 'bold')
    for y, name, label, color in ((.338, 'R320_volume', 'Centered flux on point states', WARM),
                                  (.213, 'rate', 'Exact transport of cell means', COLD)):
        fig.add_artist(plt.Line2D([.69, .731], [y+.006]*2, color=color, lw=2.6,
                                 ls='-' if color == COLD else (0, (4, 2))))
        text(.745, y, label, 10.5, color, 'bold')
        text(.745, y-.049, f"{summary[name]['rms']:.2f} Pa/s RMS", 12, INK)
    text(.69, .071, 'The physical rate is zero in both cases.', 10.5, MID)
    fig.savefig(output, dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.source, args.output)
