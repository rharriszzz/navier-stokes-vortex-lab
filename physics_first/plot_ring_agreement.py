"""R388. Two examples of the distinction between agreement and accuracy."""
import argparse
import csv
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from .plot_ring_map import INK, MUTED, RED, TEAL

BLUE = '#236392'
LINE = '#c7d7df'
EXAMPLES = (('19', '23'), ('9', '17'))


def data(folder):
    def read(path):
        with path.open() as f:
            return list(csv.DictReader(f))

    def narrow(r):
        return r['case'] == 'narrow' and r['width_mm'] == '0.0'

    readings = {r['index']: r for r in read(folder/'readings.csv') if narrow(r)}
    pairs = [r for r in read(folder/'comparisons.csv') if r['model'] == 'paired']
    examples = {(r['first'], r['second']): r for r in pairs if narrow(r)}
    # For interpretation only, overlay the independent model reference last.
    scale, = [r for r in read(Path('docs/physics-first/r387/scales.csv')) if narrow(r)]
    truth = -float(scale['effect'])/float(scale['factor'])
    assignments = {r['index']: r for r in read(Path('docs/physics-first/r387/assignments.csv'))
                   if narrow(r) and r['model'] == 'paired'}
    banned = sum(r['decision'] == 'incompatible' for r in pairs)
    misses = sum(r['decision'] == 'compatible' and r['outcomes'] == 'fail_fail' for r in pairs)
    return readings, assignments, examples, truth, len(pairs), banned, misses


def plot(folder: Path, destination: Path):
    readings, assignments, rows, truth, n, banned, misses = data(folder)
    fig = plt.figure(figsize=(15.8, 8.1), facecolor='white')

    def text(x, y, s, size=12, c=INK, bold=False):
        fig.text(x, y, s, color=c, ha='left', va='center', fontsize=size,
                 weight='bold' if bold else 'normal')

    def line(x, y, u, v):
        fig.add_artist(Line2D([x, u], [y, v], lw=1, color=LINE, transform=fig.transFigure))

    text(.04, .935, 'Can both readings be within 1% of the same slowing?', 22.6, bold=True)
    text(.04, .87, f'In {banned} of {n:,} comparisons the answer is no. In {misses} others, the '
         'readings can agree even though both miss the modeled value.', 13.1, MUTED)
    line(.04, .82, .96, .82)
    line(.5, .19, .5, .775)
    for i, ids in enumerate(EXAMPLES):
        row = rows[ids]
        x = .04+.486*i
        color = (RED, TEAL)[i]
        text(x, .75, ('No overlap', 'Almost complete overlap')[i], 17, color, True)
        text(x, .69, ('At least one tracing must miss the 1% goal.',
                     'Both underestimate the modeled slowing by about 2%.')[i], 11.8)
        ax = fig.add_axes([x+.053, .397, .366, .237])
        ax.set_xlim(7.476, 7.865)
        ax.set_ylim(0, 1)
        ax.set_xticks([7.5, 7.6, 7.7, 7.8])
        ax.set_yticks([])
        ax.spines[:].set_visible(False)
        ax.spines['bottom'].set_visible(True)
        ax.spines['bottom'].set_color(LINE)
        ax.tick_params(colors=MUTED, length=0, pad=5, labelsize=10.7)
        ax.set_xlabel('Possible slowing divided by calibration (mm²/s)', color=MUTED,
                      fontsize=11, labelpad=6)
        lo, hi = (float(F(row[k])) for k in ('lower', 'upper'))
        if (i == 0) != (lo > hi) or row['decision'] != ('incompatible', 'compatible')[i]:
            raise ValueError('review central example')
        ax.axvspan(min(lo, hi), max(lo, hi), .06, .78,
                   color=('#fcece8', '#e1f3ee')[i], zorder=0)
        for j, index in enumerate(ids):
            record = readings[index]
            l, u, v = (float(F(record[k])) for k in ('lower', 'upper', 'value'))
            a = assignments[index]
            if (l < truth < u) != (a['decision'] == 'pass'):
                raise ValueError('check model overlay')
            y = .61-.374*j
            ax.text(-.01, y, 'No. '+index, ha='right', va='center', color=INK,
                    fontsize=11.4, weight='bold', transform=ax.transAxes)
            ax.plot([l, u], [y, y], lw=8, color=BLUE, solid_capstyle='butt')
            ax.plot(v, y, 'o', ms=8.5, mec=BLUE, mfc='white', mew=2)
        ax.axvline(truth, lw=1.5, color=INK, ls=(0, (3, 3)), ymin=.025, ymax=.81)
        ax.text(truth, .91, f'Model {truth:.3f}', color=INK, ha='center', va='center', size=10.9)
        text(x, .24, f"Best possible worst error     {float(row['percent']):.4f}%", 14, color, True)
        text(x, .19, ('Still above 1.34% with the numerical allowance.',
                      'Below 0.008% even with the numerical allowance.')[i], 11.3, MUTED)
    line(.04, .14, .96, .14)
    text(.04, .092, 'Narrow point map at release. Each bar shows the values allowed by one '
         'central reading (circle). The dashed line uses the model for comparison.', 11.2, MUTED)
    text(.04, .049, 'Both readings use the same positive calibration. The strict tests keep the '
         'numerical uncertainty in each sum and difference.', 11.2, MUTED)
    fig.savefig(destination, dpi=140, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
