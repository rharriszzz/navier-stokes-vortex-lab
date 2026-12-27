"""When can two explanations fit one reported vertical alignment?"""
import argparse
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from .plot_ring_flight import LINE
from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_order import RUST
from .plot_ring_remainder import read


def plot(folder: Path, destination: Path):
    d = F(4, 5)
    results = [r for r in read(folder, 'reports') if F(r['delta']) == d]
    counts = {(r['measurement'], r['state']): int(r['comparisons'])
              for r in read(folder, 'states') if r['problem'] == 'pairs'
              and r['case'] == 'all' and r['horizontal'] == 'hidden'}
    onset = [r for r in read(folder, 'thresholds') if F(r['delta']) == d
             and r['point'] in ('zero', 'right', 'half', 'left')]
    bands = [(F(r['lower']), F(r['upper']), r['state']) for r in results
             if F(r['epsilon']) == F(1, 20) and r['state'] != 'none']
    if len(bands) != 2 or len(onset) != 4 or any(counts['combined', s] for s in ['none', 'AC']):
        raise ValueError('expected two separate bands and one signed family')
    fig = plt.figure(figsize=(13.6, 7.8))

    def text(x, y, s, size=12, color=INK, bold=False, ha='center'):
        fig.text(x, y, s, ha=ha, va='center', size=size, color=color,
                 weight='bold' if bold else 'normal')

    def line(x, y, u, v, color=LINE, lw=1):
        fig.add_artist(Line2D([x, u], [y, v], transform=fig.transFigure, color=color,
                              lw=lw, solid_capstyle='butt'))

    def pos(value):
        return .203 + .713 * float(value/d)

    def interval(lo, hi, y, color):
        line(pos(lo), y, pos(hi), y, color, 5)
        for x, fill in [(lo, 'white'), (hi, color)]:
            fig.add_artist(Line2D([pos(x)], [y], transform=fig.transFigure,
                                  marker='o', ms=10, mfc=fill, mec=color, mew=2))

    text(.04, .932, 'Which reported offsets can hide a conflict?', 21, bold=True, ha='left')
    text(.04, .864, 'Spacing 0.8 µm   ·   Both explanations must fit the same report within ±0.05 µm. '
         'The horizontal offset is unknown.', 12, MUTED, ha='left')
    line(.04, .815, .96, .815)
    text(.04, .76, 'Conflicts', 12, bold=True, ha='left')
    text(.04, .667, 'Four movements', 12, TEAL, True, 'left')
    text(.04, .55, 'Plus circulation', 12, RUST, True, 'left')
    for i in range(9):
        x = pos(F(i, 10))
        line(x, .507, x, .724)
        text(x, .76, f'{i/10:g}', 11.6, MUTED)
    for measurement, y, color in [('position', .667, TEAL), ('combined', .55, RUST)]:
        line(pos(0), y, pos(d), y, LINE, 1.4)
        for lo, hi, state in bands:
            n = counts[measurement, state]
            if n:
                interval(lo, hi, y, color)
                text(pos((lo+hi)/2), y+.037, f'{n} possible', 11.7, color, True)
                for edge in (lo, hi):
                    text(pos(edge), y-.04, f'{float(edge):.2f}', 10.5, color)
    text(pos(d/2), .444, 'Reported vertical offset (µm)     ·     Open circle excludes the endpoint. '
         'Filled circle includes it.', 11.3, MUTED)
    line(.04, .394, .96, .394)
    text(.04, .336, 'How much uncertainty would admit the three Narrow conflicts with circulation?',
         14, bold=True, ha='left')
    for i, row in enumerate(onset):
        q = F(row['report'])
        e = F(row['AB_inf'])
        x = .156 + .229*i
        if i:
            line(x-.115, .15, x-.115, .285)
        text(x, .252, f'Report {float(q):g} µm', 12, MUTED)
        qualifier = 'At least' if int(row['AB_attained']) else 'More than'
        text(x, .19, f'{qualifier} {float(e):g} µm' if e else 'Any positive amount', 13, RUST, True)
    line(.04, .117, .96, .117)
    text(.04, .06, 'The offsets repeat every 0.8 µm. Each explanation uses one fixed grid for both drawings. '
         'Counts span ten modeled maps.', 11.4, MUTED, ha='left')
    fig.savefig(destination, dpi=128, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
