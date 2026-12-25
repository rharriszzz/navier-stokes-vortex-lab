"""Plot the 9 mm underestimate limits and the stricter numerical margin test."""
import argparse
import csv
from fractions import Fraction as F
from math import ceil
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter

from .plot_ring_map import GOLD, INK, MUTED, RED, TEAL

BLUE = '#315e8a'
GRID = '#dce4e8'


def plot(folder: Path, destination: Path):
    def read(name):
        with (folder/(name+'.csv')).open() as stream:
            return list(csv.DictReader(stream))

    data = {r['scope']: r for r in read('summary')}
    trials = read('comparison')
    margins = {r['scope']: r for r in read('conditions') if r['side'] == 'lower'}
    if (len(trials) != 4 or any(r['decision'] != 'pass' for r in trials)
            or data['previous']['enclosure'] != 'inconclusive'
            or any(data[k]['enclosure'] != 'sufficient' for k in ('point', 'square', 'all'))
            or any(float(r['high_upper']) >= 0 for r in data.values())):
        raise ValueError('R376 interpretation changed')

    def outward(x):
        return f'{ceil(x*1e5)/1e5:.5f}%'

    largest = outward(-float(data['all']['low_lower']))
    observed = outward(-min(float(v['low_measured']) for v in trials))
    fig = plt.figure(figsize=(12.6, 7.1), facecolor='white')

    def label(x, y, text, size=10.7, color=INK, bold=False, align='left'):
        fig.text(x, y, text, color=color, size=size, weight='bold' if bold else 'normal',
                 ha=align, va='center')

    def panel(rect, limits, ticks, format_string):
        ax = fig.add_axes(rect)
        ax.spines[:].set_visible(False)
        ax.set(xlim=limits, ylim=(0., 4.), yticks=[], xticks=ticks)
        ax.tick_params(length=0, pad=7, labelsize=10.2, colors=MUTED)
        ax.xaxis.set_major_formatter(FormatStrFormatter(format_string))
        ax.set_axisbelow(True)
        ax.grid(axis='x', color=GRID, lw=.8)
        return ax

    label(.045, .937, 'At a 9 mm gap, one correction keeps the error below 1%', 19.8, bold=True)
    label(.045, .868, 'The velocity map underestimates how much the second ring slows spreading. '
          'The bound covers every position of the 0.500 mm grid.', 11.2, MUTED)
    label(.045, .776, 'How much of the slowing could we miss?', 12.8, bold=True)
    label(.045, .72, 'Lines cover all positions. Labels include numerical sensitivity.', 10.3, MUTED)
    label(.597, .776, 'Does the tighter bound pass?', 12.8, bold=True)
    label(.597, .72, 'The dot must clear the mark at four times the sensitivity.', 10.3, MUTED)

    left = panel([.054, .265, .455, .403], (.8, 1.021), [.8, .85, .9, .95, 1.], '%.2f%%')
    left.axvline(1., color=RED, lw=1.5, ls=(0, (4, 3)))
    box = dict(facecolor='white', edgecolor='none', pad=1.6)
    for name, y, title, color in [('previous', 3.44, 'Earlier bound for points', GOLD),
                                   ('point', 2.48, 'Points bounded directly', BLUE),
                                   ('square', 1.47, 'Full squares', BLUE),
                                   ('all', .47, 'Any width from 0 to 0.500 mm', TEAL)]:
        lo, hi = -float(data[name]['high_upper']), -float(data[name]['low_lower'])
        left.text(.8, y+.29, title, size=10.6, weight='bold', color=color, va='center', bbox=box)
        left.text(1.021, y+.29, outward(hi), ha='right', va='center',
                  size=10.6, color=color, weight='bold', bbox=box)
        left.plot([lo, hi], [y, y], lw=5.2, solid_capstyle='butt', color=color)
        left.plot([lo, hi], [y, y], '|', ms=10, mew=1.8, color=color)
    # Keep nearly coincident point checks visually distinct.
    for i, trial in enumerate(sorted(trials, key=lambda r: -float(r['measured']))):
        x = -float(trial['measured'])
        y = 2.29 if i != 1 else 2.12
        left.errorbar(x, y, xerr=[[x+float(trial['high_measured'])],
                                   [-float(trial['low_measured'])-x]], fmt='o', color=INK,
                      ms=3.6, capsize=2.7, lw=1.35)
    left.set_xlabel('Underestimate as a percentage of the slowing', labelpad=9, color=MUTED)

    right = panel([.605, .265, .343, .403], (0., .025), [0., .005, .01, .015, .02, .025], '%.3f')
    for name, y, title, color in [('previous', 3.12, 'Earlier point bound', GOLD),
                                  ('point', 1.2, 'Direct point bound', TEAL)]:
        row = margins[name]
        room = F(row['center'])
        required = 4*max(room-F(row['low']), F(row['high'])-room)
        right.text(0., y+.55, title, size=11, weight='bold', va='center', color=color, bbox=box)
        right.plot([0, float(room)], [y, y], color=color, lw=5, solid_capstyle='butt')
        right.plot(float(room), y, 'o', ms=8.3, color=color)
        right.plot(float(required), y, '|', color=INK, mew=2.8, ms=22)
        status = 'Pass' if room > required else 'Inconclusive'
        right.text(0., y-.48, f'Margin {float(room):.5f}    Threshold {float(required):.5f}',
                   color=INK, size=10.3, va='center', bbox=box)
        right.text(0., y-.84, status, color=color, size=10.4, weight='bold', va='center', bbox=box)
    right.set_xlabel('Room before 1% (percentage points)', labelpad=9, color=MUTED)
    label(.045, .095, f'Four dots on the left show point checks. The largest reaches {observed} '
          f'with sensitivity. The bound over all widths reaches {largest}.', 10.7, INK, True)
    label(.045, .042, 'The model uses exact readings and known outlines at release. '
          'The reconstruction treats each reading as the average over a 0.500 mm square.', 10.2, MUTED)
    fig.savefig(destination, dpi=150, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.directory, args.destination)
