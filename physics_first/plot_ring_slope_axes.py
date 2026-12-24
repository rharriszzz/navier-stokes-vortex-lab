"""Show the R374 pointwise upper envelope and the strict test over the full width interval."""
import argparse
import csv
from fractions import Fraction as F
from math import ceil
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from .plot_ring_map import GOLD, INK, MUTED, RED, TEAL


def plot(folder: Path, destination: Path):
    def read(name):
        with (folder/(name+'.csv')).open() as stream:
            return list(csv.DictReader(stream))

    constraints = read('conditions')
    summaries = {float(r['assumed_min_mm']): r for r in read('summary')}
    fig = plt.figure(figsize=(11.75, 6.55))

    def label(x, y, text, size=10.6, color=INK, bold=False, align='left'):
        fig.text(x, y, text, fontsize=size, color=color, weight='bold' if bold else 'normal',
                 va='center', ha=align)

    label(.05, .94, 'The full square gives the largest error bound', 19, bold=True)
    label(.05, .873, 'At the 7 mm gap, we bound the error in the partner ring’s effect on spreading '
          'at every position of a 0.500 mm grid.', 10.9, MUTED)
    label(.05, .78, 'Upper bound on absolute error', 12.3, bold=True)
    ax = fig.add_axes([.113, .28, .455, .44])
    ax.set(xlim=(0., .610), ylim=(.925, 1.006))
    ticks = [.93, .94, .95, .96, .97, .98, .99, 1.]
    ax.set_yticks(ticks, labels=[f'{v:.2f}%' for v in ticks])
    ax.set_xticks(np.arange(6)/10, labels=['0', '0.1', '0.2', '0.3', '0.4', '0.5'])
    ax.tick_params(length=0, pad=7, labelcolor=MUTED, labelsize=9.8)
    ax.spines[:].set_visible(False)
    ax.hlines(ticks, 0., .5, lw=.65, color='#dbe4e9', zorder=0)
    ax.set_axisbelow(True)
    ax.set_xlabel('Actual square width (mm)', labelpad=8, color=INK, fontsize=10.6, x=.25/.61)
    ax.hlines(1., 0., .5, color=RED, lw=1.3, linestyle=(0, (4, 3)))
    ax.text(.005, .996, '1% limit', fontsize=10, color=RED, va='top')
    w = np.linspace(0., .5, 501)
    for a, color, text in [(.418, TEAL, 'Use 0.418–0.500 mm'), (.5, '#446290', 'Use 0.500 mm')]:
        rows = [r for r in constraints if float(r['assumed_min_mm']) == a]
        t = 1-4*w*w
        envelope = np.max([float(1-F(r['margin_low']))-float(F(r['rate_low']))*t for r in rows],
                          axis=0)
        if abs(envelope.max()-float(summaries[a]['largest_all'])) > 1e-14:
            raise ValueError('envelope inconsistent with summary')
        ax.plot(w, envelope, lw=2.55, color=color)
        ax.scatter([w[-1]], [envelope[-1]], color=color, s=38, zorder=3, clip_on=False)
        ax.text(.005, envelope[0]+.007, text, color=color, weight='bold', fontsize=10, va='bottom')
        endpoint = ceil(1e5*envelope[-1])/1e5
        ax.text(.515, envelope[-1], f'{endpoint:.5f}%', color=color, fontsize=10, va='center')

    label(.622, .78, 'Margin after the stricter test', 12.3, bold=True)
    label(.622, .699, 'Width used (mm)', 10.3, MUTED)
    label(.946, .699, 'Percentage points', 10.3, MUTED, align='right')
    for i, a in enumerate([.5, .475, .45, .425, .418, .417]):
        row = summaries[a]
        text = f'{a:.3f}' if a == .5 else f'{a:.3f}–0.500'
        y = .637-i*.063
        color = TEAL if row['all_widths'] == 'sufficient' else GOLD
        label(.622, y, text, 11, INK, a in (.418, .417))
        label(.946, y, f"{float(row['slack_all']):+.6f}".replace('-', '−'), 11, color,
              a in (.418, .417), 'right')
    label(.622, .245, 'A positive margin covers all actual widths.', 10.3, TEAL)
    label(.622, .195, 'At 0.417 mm the result is inconclusive.', 10.3, GOLD)
    label(.05, .109, 'The curves include numerical sensitivity. The stricter test requires '
          'the distance from 1% to exceed four times that sensitivity.', 10.2, MUTED)
    label(.05, .057, 'Zero width means a point sample. The model uses exact square averages and '
          'known outlines enclosing half the circulation.', 10.2, MUTED)
    fig.savefig(destination, dpi=150, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.directory, args.destination)
