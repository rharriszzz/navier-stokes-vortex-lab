"""Compare the allowances and the sufficient widths at identical physical inputs."""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from .plot_ring_map import INK, MUTED, TEAL


def plot(folder: Path, destination: Path):
    def read(name):
        with (folder/(name+'.csv')).open() as stream:
            return list(csv.DictReader(stream))

    controls = read('interaction')
    rows = read('comparison')
    widths = np.array([float(r['assumed_mm']) for r in rows])
    u = (widths/.5)**2
    weights = np.array([(1-u)**2, 2*u*(1-u), u**2])
    fig = plt.figure(figsize=(11.2, 6.7))
    old_color = '#586f96'

    def label(x, y, text, color=INK, size=11, bold=False):
        fig.text(x, y, text, fontsize=size, color=color, weight='bold' if bold else 'normal',
                 va='center')

    label(.05, .943, 'How much can the two grid shifts add together?', size=19, bold=True)
    label(.05, .879, 'The rings start with a 7 mm gap. Grid spacing and the true width of each '
          'averaging square are 0.500 mm.', MUTED, 10.8)
    label(.05, .797, 'Upper allowance for the interaction', size=12.1, bold=True)
    label(.546, .797, 'Which widths cover every position?', size=12.1, bold=True)
    ax = fig.add_axes([.128, .307, .335, .425])
    ax.set(xlim=(0, .5), ylim=(0, .0036))
    ax.set_xticks([0., .1, .2, .3, .4, .5])
    ticks = np.arange(8)*.0005
    ax.set_yticks(ticks, labels=[format(y, '.4f') if y else '0' for y in ticks])
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=7, labelsize=9.8, labelcolor=MUTED)
    ax.grid(axis='y', color='#dde6ea', lw=.7)
    ax.set_axisbelow(True)
    for key, color in [('previous', old_color), ('mixed', TEAL)]:
        y = np.array([float(r['high_'+key]) for r in controls]) @ weights
        ax.plot(widths, y, color=color, lw=2.6)
    ax.text(.016, .00272, 'Allow each contribution\nto add in the same direction',
            color=old_color, fontsize=10.2)
    ax.text(.016, .00066, 'Sum with signs first', color=TEAL, fontsize=10.2)
    ax.set_ylabel('Percentage points', color=INK, labelpad=9)
    ax.set_xlabel('Assumed width (mm)', color=INK, labelpad=8)
    ax = fig.add_axes([.575, .307, .356, .425])
    ax.set(xlim=(.38, .5), ylim=(-.25, 1.93))
    ax.set_xticks(np.arange(38, 51, 2)/100)
    ax.set_yticks([])
    ax.tick_params(length=0, pad=7, labelsize=9.8, labelcolor=MUTED)
    ax.spines[:].set_visible(False)
    for i, (key, color, text) in enumerate([('previous', old_color, 'Earlier allowance'),
                                           ('current', TEAL, 'Signed integration')]):
        edge = next(float(r['assumed_mm']) for r in rows if r[key] == 'sufficient')
        y = 1.1-i*.97
        ax.hlines(y, .38, .50, color='#e3e9ec', lw=14)
        ax.hlines(y, edge, .50, color=color, lw=14)
        ax.text(.38, y+.32, text, color=color, fontsize=10.5, weight='bold')
        ax.text(edge, y, f'  {edge:.3f} to 0.500 mm', color='white', va='center', fontsize=10.2,
                weight='bold')
    ax.set_xlabel('Assumed width (mm)', color=INK, labelpad=8)
    label(.05, .135, 'Both allowances include numerical sensitivity. The interaction is too '
          'small to give its sign reliably.', MUTED, 10.4)
    label(.05, .081, 'Colored bars show sufficient widths in 0.001 mm steps. '
          'The gray part needs other evidence.', MUTED, 10.4)
    fig.savefig(destination, dpi=150, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.directory, args.destination)
