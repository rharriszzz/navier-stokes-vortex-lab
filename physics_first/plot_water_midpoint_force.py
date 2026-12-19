"""R332. Plot the two errors and their sum from the signed archive."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import NullLocator

from .plot_isobar_budget import COLD, GRAY, INK, LINE, MID, WARM


def plot(source: Path, output: Path):
    grids = json.loads((source/'controls.json').read_text())['grids']
    with (source/'phases.csv').open() as stream:
        rows = [r for r in csv.DictReader(stream) if int(r['n']) == 256]
    if ([int(r['phase']) for r in rows] != list(range(256)) or
            [g['n'] for g in grids] != [64, 128, 256] or
            not all(g['checks']['pressure']['passed'] for g in grids)):
        raise ValueError('expected the three checked grids')
    fig = plt.figure(figsize=(12, 8.2), facecolor='white')

    def label(x, y, message, size=11, color=GRAY, weight='normal'):
        fig.text(x, y, message, color=color, fontsize=size, weight=weight)

    def panel(x, y, w, h, title):
        ax = fig.add_axes([x, y, w, h])
        ax.spines[:].set_visible(False)
        ax.set_axisbelow(True)
        ax.tick_params(length=0, pad=7, colors=GRAY)
        ax.grid(axis='y', lw=.75, color=LINE)
        ax.set_title(title, loc='left', pad=12, color=INK, fontsize=13, weight='bold')
        return ax

    label(.045, .936, 'A finer grid leaves a false acceleration in the water', 19, INK, 'bold')
    label(.045, .887, 'At constant physical pressure, acceleration and curl should both be zero. Each grid uses the same 18–22 °C wave.', 11.7)
    styles = [('full', 'Full inversion', COLD, 'o', '-'),
              ('added', 'Added by the midpoint formula', WARM, 's', '--'),
              ('midpoint', 'Midpoint total', MID, '^', '-')]
    left = panel(.084, .480, .365, .245, 'Acceleration RMS  (m/s²)')
    right = panel(.581, .480, .365, .245, 'Curl RMS  (10⁻⁶ s⁻², log scale)')
    bottom = panel(.084, .116, .862, .235, 'Vertical acceleration on 256² cells  (m/s²)')
    for ax in (left, right):
        ax.set(xticks=range(3), xticklabels=['64²', '128²', '256²'], xlim=(-.09, 2.09))
    left.set(ylim=(0, 20.5), yticks=range(0, 21, 5))
    right.set_yscale('log')
    right.set(ylim=(6, 3400), yticks=[10, 30, 100, 300, 1000, 3000],
              yticklabels=['10', '30', '100', '300', '1,000', '3,000'])
    right.yaxis.set_minor_locator(NullLocator())
    bottom.set(xlim=(0, 256), xticks=range(0, 257, 32), ylim=(-11, 11), yticks=range(-10, 11, 5))
    bottom.set_xlabel('Face position in phase intervals along one wavelength', labelpad=10, color=GRAY, fontsize=11)
    bottom.axhline(0., color=GRAY, lw=1)
    for name, title, color, marker, style in styles:
        for ax, key, scale in ((left, 'accel', 1), (right, 'curl', 1.e6)):
            values = [g['stats'][name][key]['rms']*scale for g in grids]
            if not all(ax.get_ylim()[0] < v < ax.get_ylim()[1] for v in values):
                raise ValueError('RMS outside plotting range')
            ax.plot(range(3), values, style, color=color, marker=marker, label=title,
                    linewidth=2.2, markersize=7, markeredgecolor='white', markeredgewidth=.7)
        values = [float(r[name+'_accel_y']) for r in rows]
        if max(map(abs, values)) >= 11:
            raise ValueError('profile outside plotting range')
        bottom.plot(range(257), [values[-1]]+values, style, color=color, linewidth=2.1)
    left.legend(loc='center', ncol=3, bbox_to_anchor=(.5, .828), bbox_transform=fig.transFigure,
                frameon=False, handlelength=2.8, columnspacing=3.5, fontsize=11.5, labelcolor=INK)
    fig.savefig(output, dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.source, args.output)
