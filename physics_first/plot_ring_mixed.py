"""What part of the observed margin could be consumed by the interaction alone?"""
import argparse
import csv
import math
from pathlib import Path

import matplotlib.pyplot as plt

from .plot_ring_map import INK, MUTED, TEAL, GOLD


def plot(folder: Path, destination: Path):
    with (folder/'comparison.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != 3 or any(r['interaction_decision'] != 'room' for r in rows):
        raise ValueError('unexpected interaction inventory')
    fig = plt.figure(figsize=(11.7, 6.1))
    def label(x, y, s, size=11, color=INK, bold=False, ha='left'):
        fig.text(x, y, s, fontsize=size, color=color, weight='bold' if bold else 'normal',
                 ha=ha, va='center')
    label(.046, .917, 'The interaction fits within the observed margin at every gap', 18.7, bold=True)
    label(.046, .833, 'Each bar represents the smallest margin observed at that gap after numerical '
          'sensitivity. Numbers are percentage points.', 11.2, MUTED)
    for x, text in ((.051, 'Gap'), (.285, 'Share of margin'), (.575, 'Margin'), (.733, 'Interaction'),
                    (.901, 'Left over')):
        label(x, .732, text, 11.2, INK, True, 'center' if x > .1 else 'left')
    for i, row in enumerate(rows):
        y = .628-i*.148
        allowance = float(row['high_interaction_pct'])
        margin = float(row['low_observed'])
        left = float(row['low_interaction_left'])
        share = allowance/margin
        label(.051, y, f'{7+i} mm', 12.6, INK, True)
        bar = fig.add_axes([.139, y-.026, .295, .052])
        bar.barh(0, 1., color='#c8e5de', height=1.)
        bar.barh(0, share, color=GOLD, height=1.)
        bar.set(xlim=(0, 1), ylim=(-.5, .5))
        bar.set_axis_off()
        label(.452, y, f'{share:.1%}', 11, GOLD, True)
        for x, val, rnd, c in ((.575, margin, math.floor, INK), (.733, allowance, math.ceil, GOLD),
                               (.901, left, math.floor, TEAL)):
            label(x, y, f'{rnd(val*1e5)/1e5:.5f}', 12.3, c, True, 'center')
    fig.add_artist(plt.Line2D([.045, .958], [.245, .245], color='#bfd5da'))
    label(.046, .178, 'Brown is the largest allowance for the combined effect beyond adding the two '
          'individual shifts. Green is the remaining margin.', 10.9)
    label(.046, .101, '0.5 mm grid with cubic interpolation. The interaction bound covers any translation '
          'of the modeled grid.', 10.8, MUTED)
    label(.046, .050, 'Each starting margin comes from 64 tested positions. The shifts along each axis '
          'still need a check between samples.', 10.8, MUTED)
    fig.savefig(destination, dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
