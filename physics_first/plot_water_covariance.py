"""R335. Plot the signed acceleration balance and its change with cell size."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, LogLocator, MaxNLocator, NullLocator

from .plot_isobar_budget import GRAY, INK, LINE, MID, WARM


def plot(source: Path, output: Path):
    data = json.loads((source/'controls.json').read_text())
    grids = data['grids']
    with (source/'phases.csv').open() as stream:
        rows = [r for r in csv.DictReader(stream) if int(r['n']) == 256]
    if ([int(r['phase']) for r in rows] != list(range(256))
            or [g['n'] for g in grids] != [64, 128, 256] or 'decision' not in data):
        raise ValueError('three completed grids required')

    fig = plt.figure(figsize=(12, 7.5), facecolor='white')
    fig.text(.052, .928, 'How much false acceleration remains?', color=INK, fontsize=20, weight='bold')
    fig.text(.052, .875, 'Water at uniform pressure, 18–22 °C. The physical acceleration is zero everywhere.',
             color=GRAY, fontsize=12)

    def panel(bounds, title):
        ax = fig.add_axes(bounds)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=7, colors=GRAY)
        ax.set_axisbelow(True)
        ax.grid(axis='y', color=LINE, lw=.8)
        ax.set_title(title, color=INK, loc='left', fontsize=13, weight='bold', pad=12)
        return ax

    rms = panel([.102, .17, .33, .58], 'RMS acceleration  (m/s²)')
    rms.set_yscale('log')
    rms.set(xlim=(-.32, 2.32), xticks=[0, 1, 2], xticklabels=['64²', '128²', '256²'])
    rms.set_xlabel('Number of cells', color=GRAY, labelpad=10)
    rms.yaxis.set_major_locator(LogLocator(numticks=8))
    rms.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f'{x:g}'))
    rms.yaxis.set_minor_locator(NullLocator())
    for key, label, color, marker in (('full', 'Uniform cell', INK, 's'),
                                      ('sum', 'With neighbors', MID, 'o')):
        values = [g['stats'][key]['accel']['rms'] for g in grids]
        rms.plot(range(3), values, color=color, lw=2.4, marker=marker, markersize=9,
                 markeredgecolor='white', label=label)
        for k, value in enumerate(values):
            above = key == 'full'
            rms.annotate(f'{value:.3g}', (k, value), xytext=(0, 10 if above else -11),
                         textcoords='offset points', ha='center', va='bottom' if above else 'top',
                         color=color, fontsize=11, weight='bold',
                         bbox=dict(fc='white', ec='none', pad=.6))
    rms.margins(y=.14)
    rms.legend(loc='lower left', frameon=False, labelcolor=INK, fontsize=11, labelspacing=.7)
    fig.text(.102, .045, 'Each vertical interval is a factor of ten.', color=GRAY, fontsize=10.5)

    faces = panel([.55, .545, .395, .205], 'Vertical acceleration on 256² cells')
    residual = panel([.55, .17, .395, .225], 'Sum on the same faces')
    for ax, unit in ((faces, 'm/s²'), (residual, 'mm/s²')):
        ax.set(xlim=(0, 10), xticks=range(0, 11, 2))
        ax.set_ylabel(unit, color=GRAY, labelpad=7)
        ax.yaxis.set_major_locator(MaxNLocator(nbins=4, symmetric=True))
        ax.axhline(0, color=GRAY, lw=1)
    for key, label, color in (('full', 'Uniform cell', INK), ('estimate', 'Neighbor estimate', WARM),
                              ('sum', 'Sum', MID)):
        ax = residual if key == 'sum' else faces
        values = [(1000 if key == 'sum' else 1)*float(r[key+'_accel_y']) for r in rows]
        ax.plot([10*k/256 for k in range(257)], values+values[:1], color=color, lw=2.3, label=label)
    faces.legend(loc='lower center', ncol=2, bbox_to_anchor=(.5, -.43),
                 fontsize=10.5, frameon=False, labelcolor=INK)
    faces.tick_params(labelbottom=False)
    residual.set_xlabel('Horizontal position  (cm)', color=GRAY, labelpad=10)
    fig.text(.55, .045, 'The lower panel uses millimetres per second squared.', color=GRAY, fontsize=10.5)
    fig.savefig(output, dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.source, args.output)
