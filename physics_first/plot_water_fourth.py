"""R337. Plot refinement and the two contributions to the finest total."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, LogLocator, MaxNLocator, NullLocator

from .plot_isobar_budget import COLD, GRAY, INK, LINE, MID, WARM


def plot(source: Path, output: Path):
    report = json.loads((source/'controls.json').read_text())
    grids = report['grids']
    profile = source/'phases.csv'
    with profile.open() as stream:
        rows = [r for r in csv.DictReader(stream) if int(r['n']) == 256]
    if ([int(r['phase']) for r in rows] != list(range(256))
            or [g['n'] for g in grids] != [64, 128, 256] or 'decision' not in report
            or report['phases_sha256'] != sha256(profile.read_bytes()).hexdigest()):
        raise ValueError('complete grids and matching profiles required')
    fig = plt.figure(figsize=(12.5, 6.7), facecolor='white')
    fig.text(.055, .91, 'False pressure change in steadily moving water',
             color=INK, fontsize=21, weight='bold')
    fig.text(.055, .852, 'Every reading uses the same four neighbors. The pressure in the water stays constant.',
             color=GRAY, fontsize=12)

    def panel(bounds, title):
        ax = fig.add_axes(bounds)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=8, colors=GRAY, labelsize=10.5)
        ax.set_axisbelow(True)
        ax.grid(axis='y', color=LINE, lw=.8)
        ax.set_title(title, color=INK, loc='left', fontsize=13, weight='bold', pad=14)
        return ax

    left = panel([.092, .26, .33, .47], 'RMS pressure rate  (Pa/s)')
    left.set_yscale('log')
    left.set(xlim=(-.25, 2.25), xticks=[0, 1, 2], xticklabels=['64²', '128²', '256²'])
    left.set_xlabel('Number of cells', color=GRAY, labelpad=8)
    left.yaxis.set_major_locator(LogLocator(numticks=8))
    left.yaxis.set_minor_locator(NullLocator())
    left.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:,g}'))
    for key, label, color, mark in [('centered', 'Second order', WARM, 's'),
                                     ('fourth', 'Fourth order', INK, 'o'),
                                     ('exact', 'Exact motion', MID, 'D')]:
        rms = [g['stats'][key+'_adjusted']['rms'] for g in grids]
        left.plot(range(3), rms, color=color, marker=mark, lw=2.4, markersize=9,
                  markeredgecolor='white', label=label)
        for i, v in enumerate(rms):
            text = f'{v:,.0f}' if v >= 1000 else f'{v:.3g}'
            left.annotate(text, (i, v), xytext=(0, 9), textcoords='offset points',
                          ha='center', va='bottom', weight='bold', color=color, fontsize=10.5,
                          bbox=dict(fc='white', ec='none', pad=.6))
    left.margins(y=.115)
    left.legend(loc='upper center', bbox_to_anchor=(.5, -.26), ncol=3, frameon=False,
                labelcolor=INK, fontsize=10, columnspacing=1, handletextpad=.45)

    right = panel([.551, .26, .394, .47], 'Fourth order on 256² cells  (Pa/s)')
    right.set(xlim=(0, 10), xticks=range(0, 11, 2))
    right.yaxis.set_major_locator(MaxNLocator(nbins=6, symmetric=True))
    right.set_xlabel('Horizontal position along the bottom row  (cm)', color=GRAY, labelpad=8)
    right.axhline(0, color=GRAY, lw=.9)
    for key, label, color, style in [('fourth', 'Total', INK, '-'),
                                     ('added', 'From transport', COLD, '--'),
                                     ('exact', 'From averaging', MID, '-')]:
        values = [float(r[key+'_adjusted']) for r in rows]
        right.plot([10*k/256 for k in range(257)], values+values[:1], color=color, lw=2.3,
                   ls=style, label=label)
    right.legend(loc='upper center', bbox_to_anchor=(.5, -.26), ncol=3, frameon=False,
                 labelcolor=INK, fontsize=10, columnspacing=1.25, handletextpad=.5)
    fig.savefig(output, dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.source, args.output)
