"""R336. Plot the effects of averaging and transport on pressure rate."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, LogLocator, MaxNLocator, NullLocator

from .plot_isobar_budget import GRAY, INK, LINE, MID, WARM


def plot(source: Path, output: Path):
    data = json.loads((source/'controls.json').read_text())
    grids = data['grids']
    profile = source/'phases.csv'
    with profile.open() as stream:
        rows = [r for r in csv.DictReader(stream) if int(r['n']) == 256]
    if ([int(r['phase']) for r in rows] != list(range(256))
            or [g['n'] for g in grids] != [64, 128, 256] or 'decision' not in data
            or data['phases_sha256'] != sha256(profile.read_bytes()).hexdigest()):
        raise ValueError('three complete grids and the matching signed profiles required')

    fig = plt.figure(figsize=(12, 7.5), facecolor='white')
    fig.text(.055, .923, 'How much false pressure change remains?', color=INK, fontsize=20, weight='bold')
    fig.text(.055, .869, 'Water at 18–22 °C moves at constant pressure. The physical rate is zero everywhere.',
             color=GRAY, fontsize=12)

    def panel(bounds, title):
        ax = fig.add_axes(bounds)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=7, colors=GRAY)
        ax.set_axisbelow(True)
        ax.grid(axis='y', color=LINE, lw=.8)
        ax.set_title(title, color=INK, loc='left', fontsize=13, weight='bold', pad=13)
        return ax

    rms = panel([.095, .18, .325, .57], 'RMS pressure rate  (Pa/s)')
    rms.set_yscale('log')
    rms.set(xlim=(-.3, 2.3), xticks=[0, 1, 2], xticklabels=['64²', '128²', '256²'])
    rms.set_xlabel('Number of cells', color=GRAY, labelpad=9)
    rms.yaxis.set_major_locator(LogLocator(numticks=9))
    rms.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f'{x:,g}'))
    rms.yaxis.set_minor_locator(NullLocator())
    for key, label, color, marker in [('centered_adjusted', 'Centered transport', WARM, 's'),
                                      ('exact_adjusted', 'Exact motion', MID, 'o')]:
        values = [g['stats'][key]['rms'] for g in grids]
        rms.plot(range(3), values, color=color, lw=2.5, marker=marker, markersize=10,
                 markeredgecolor='white', label=label)
        for k, value in enumerate(values):
            label = f'{value:,.0f}' if value >= 1000 else f'{value:.3g}'
            rms.annotate(label, (k, value), xytext=(0, 14), textcoords='offset points',
                         ha='center', va='bottom', color=color, fontsize=11, weight='bold',
                         bbox=dict(fc='white', ec='none', pad=.6))
    rms.margins(y=.14)
    rms.legend(loc='lower left', bbox_to_anchor=(-.05, -.025), frameon=False,
               labelcolor=INK, fontsize=10.5)
    fig.text(.095, .043, 'Both curves use the four neighboring cells.', color=GRAY, fontsize=10.5)

    centered = panel([.555, .56, .39, .19], 'Centered transport on 256² cells')
    exact = panel([.555, .18, .39, .205], 'Exact motion with neighbors on 256² cells')
    for ax, unit in ((centered, 'Pa/s'), (exact, 'mPa/s')):
        ax.set(xlim=(0, 10), xticks=range(0, 11, 2))
        ax.set_ylabel(unit, color=GRAY, labelpad=6)
        ax.yaxis.set_major_locator(MaxNLocator(nbins=4, symmetric=True))
        ax.axhline(0, color=GRAY, lw=1)
    for key, label, color in [('centered_full', 'Uniform cell', INK),
                              ('centered_adjusted', 'With neighbors', WARM),
                              ('exact_adjusted', 'With neighbors', MID)]:
        ax = exact if key == 'exact_adjusted' else centered
        values = [(1000 if ax is exact else 1)*float(row[key]) for row in rows]
        ax.plot([10*k/256 for k in range(257)], values+values[:1], color=color, lw=2.3, label=label)
    centered.tick_params(labelbottom=False)
    centered.legend(loc='lower center', ncol=2, bbox_to_anchor=(.5, -.46),
                    fontsize=10.5, frameon=False, labelcolor=INK)
    exact.set_xlabel('Horizontal position  (cm)', color=GRAY, labelpad=9)
    fig.text(.555, .043, 'The lower plot uses millipascals per second.', color=GRAY, fontsize=10.5)
    fig.savefig(output, dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.source, args.output)
