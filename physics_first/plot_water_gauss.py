"""R334. Grid comparison and the much smaller signed two-sample error."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, LogLocator, NullLocator

from .plot_isobar_budget import GRAY, INK, LINE, MID, WARM


def plot(source: Path, output: Path):
    data = json.loads((source/'controls.json').read_text())
    grids = data['grids']
    with (source/'phases.csv').open() as stream:
        rows = [r for r in csv.DictReader(stream) if int(r['n']) == 256]
    if ([int(r['phase']) for r in rows] != list(range(256))
            or [g['n'] for g in grids] != [64, 128, 256] or 'close' not in data):
        raise ValueError('three complete grids required')
    fig = plt.figure(figsize=(12, 7.5), facecolor='white')
    fig.text(.056, .926, 'Two samples leave cell averaging as the main source of error',
             color=INK, fontsize=18.5, weight='bold')
    fig.text(.056, .875, 'Water at constant pressure, 18–22 °C. Each sampling error is measured against full inversion of the same cells.',
             color=GRAY, fontsize=11.4)

    def panel(bounds, title):
        ax = fig.add_axes(bounds)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=7, colors=GRAY)
        ax.set_axisbelow(True)
        ax.grid(axis='y', color=LINE, lw=.8)
        ax.set_title(title, color=INK, loc='left', fontsize=13, weight='bold', pad=16)
        return ax

    rms = panel([.105, .185, .34, .56], 'RMS acceleration  (m/s²)')
    rms.set_yscale('log')
    rms.set(xlim=(-.32, 2.32), xticks=[0, 1, 2], xticklabels=['64²', '128²', '256²'])
    rms.set_xlabel('Number of cells', color=GRAY, labelpad=10)
    rms.yaxis.set_major_locator(LogLocator(numticks=10))
    rms.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f'{x:.5f}'.rstrip('0').rstrip('.')))
    rms.yaxis.set_minor_locator(NullLocator())
    for key, label, color, marker in (('full', 'Cell averaging', INK, 's'),
                                      ('one', 'One sample', WARM, '^'),
                                      ('two', 'Two samples', MID, 'o')):
        values = [g['stats'][key]['accel']['rms'] for g in grids]
        rms.plot(range(3), values, color=color, lw=2.3, marker=marker, markersize=8,
                 markeredgecolor='white', label=label)
        for k, value in enumerate(values):
            above = key == 'two' or (key == 'full') == (k == 0)
            text = f'{value:.7f}' if key == 'two' else f'{value:.3g}'
            rms.annotate(text, (k, value), xytext=(0, 10 if above else -11),
                         textcoords='offset points', ha='center', va='bottom' if above else 'top',
                         color=color, fontsize=10.5, weight='bold',
                         bbox=dict(fc='white', ec='none', pad=.6))
    rms.margins(y=.12)
    rms.legend(loc='center', frameon=True, framealpha=1, edgecolor='white', fontsize=11,
               labelcolor=INK, borderpad=.6, labelspacing=.62)
    fig.text(.105, .055, 'Each vertical interval is a factor of ten.', color=GRAY, fontsize=10.5)

    wave = panel([.56, .185, .39, .56], 'Two samples on 256² cells')
    wave.set(xlim=(0, 256), xticks=range(0, 257, 32))
    wave.set_xlabel('Vertical face position in phase intervals', color=GRAY, labelpad=10)
    wave.set_ylabel('Added vertical acceleration  (µm/s²)', color=GRAY, labelpad=8)
    wave.axhline(0, lw=1, color=GRAY)
    for key, label, color, style in (('two', 'Cell averages', MID, '-'),
                                      ('limit', 'Point prediction', INK, '--')):
        values = [1.e6*float(r[key+'_accel_y']) for r in rows]
        wave.plot(range(257), [values[-1]]+values, style, color=color,
                  lw=3.5 if key == 'two' else 1.3, label=label)
    wave.legend(loc='lower left', ncol=1, bbox_to_anchor=(.035, .085), fontsize=10, frameon=False, labelcolor=INK)
    wave.margins(y=.16)
    fig.text(.56, .055, 'The point prediction uses the same 2 K temperature amplitude.',
             color=GRAY, fontsize=10.5)
    fig.savefig(output, dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.source, args.output)
