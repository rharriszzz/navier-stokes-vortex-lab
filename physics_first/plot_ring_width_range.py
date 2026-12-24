"""Plot the distinction between a fixed-site pass and a sufficient uniform bound."""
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

    data = read('decisions')
    x = np.array([float(r['assumed_mm']) for r in data])
    edge = next(float(r['upper_mm']) for r in read('crossings') if r['boundary'])
    known = next(float(r['assumed_mm']) for r in data if int(r['known_pass']) == 3)
    signed = np.array([float(r['high_upper']) for r in data])
    decision = 1-np.array([float(r['minimum_slack']) for r in data])
    fig = plt.figure(figsize=(11.2, 7.2))

    def label(x, y, text, color=INK, size=11, bold=False):
        fig.text(x, y, text, fontsize=size, color=color, weight='bold' if bold else 'normal',
                 va='center')

    label(.055, .942, 'How much correction works wherever the grid starts?', size=18.5, bold=True)
    label(.055, .886, 'The true square width and grid spacing are 0.500 mm. The two vortex '
          'rings start with a 7 mm gap.', MUTED)
    label(.055, .802, 'Upper limit on the overestimate of the partner’s slowing', size=12, bold=True)
    ax = fig.add_axes([.137, .308, .795, .45])
    ax.set(xlim=(.34, .5), ylim=(.979, 1.018))
    ax.axvspan(edge, .5, color='#e7f5ef')
    ax.set_xticks(np.arange(34, 51, 2)/100)
    ticks = np.arange(98., 101.6, .5)/100
    ax.set_yticks(ticks, labels=[f'{y:.3f}%' for y in ticks])
    ax.tick_params(length=0, pad=7, labelcolor=MUTED, labelsize=10.2)
    ax.spines[:].set_visible(False)
    ax.grid(axis='y', color='#dae5e7', lw=.8)
    ax.set_axisbelow(True)
    ax.axhline(1., lw=1.15, color=MUTED, ls='--')
    ax.axvline(edge, lw=1.3, color=TEAL, ls='--')
    ax.axvline(known, lw=1, color=GOLD, ls=':')
    ax.plot(x, signed, color='#386e9b', lw=2.3)
    ax.plot(x, decision, color=INK, lw=2.3)
    ax.scatter([known], [decision[round(known*1000)]], color=GOLD, s=45, zorder=4)
    ax.scatter([edge], [1.], edgecolor=TEAL, facecolor='white', s=50, lw=2, zorder=4)
    ax.text(.394, 1.0136, 'Three positions pass\nat 0.382 mm', ha='left', color=GOLD,
            fontsize=10.5, va='center', weight='bold')
    ax.annotate('', (known, decision[round(known*1000)]), xytext=(.393, 1.0134),
                arrowprops=dict(arrowstyle='->', color=GOLD, shrinkB=6))
    ax.text(.471, 1.0135, 'All positions pass\nabove 0.44265… mm', color=TEAL, fontsize=10.5,
            ha='center', va='center', weight='bold')
    ax.text(.35, .9879, 'The bound leaves\nthese widths open', color=MUTED,
            fontsize=10.5, va='center')
    ax.set_xlabel('Assumed square width (mm)', labelpad=10, color=INK, fontsize=11.5)
    ax.legend(labels=['Upper bound with four times the sensitivity', 'Upper bound with sensitivity'],
              handles=[ax.lines[-1], ax.lines[-2]], loc='upper center',
              bbox_to_anchor=(.50, -.29), frameon=False, labelcolor=INK, ncol=2, fontsize=10.5)
    label(.055, .072, 'The dark curve must fall below 1% for a resolved pass. '
          'A higher value alone cannot show that a grid position misses.', MUTED, 10.4)
    fig.savefig(destination, dpi=150, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.directory, args.destination)
