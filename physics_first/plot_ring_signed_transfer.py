"""Plot earlier and signed limits with direct checks and the actual modeled area rates."""
import argparse
import csv
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from .plot_ring_map import INK, MUTED, TEAL, RED

NAMES = {'core_low': '1.8 mm core', 'tilt_low': '25° tilt', 'tilt_high': '35° tilt'}
PRIOR = '#818b9a'


def endpoints(lo, hi):
    """Round limits outward on the displayed percentage scale."""
    def format_one(x, direction):
        value = Decimal.from_float(x).quantize(Decimal('.001'), rounding=direction)
        return f'{value:+.3f}%'.replace('-', '−')
    return format_one(lo, ROUND_FLOOR)+'  to  '+format_one(hi, ROUND_CEILING)


def plot(folder: Path, destination: Path):
    with (folder/'changes.csv').open(newline='') as stream:
        records = list(csv.DictReader(stream))
    path = Path(__file__).resolve().parents[1]/'docs/physics-first/r349/rates.csv'
    with path.open(newline='') as stream:
        rates = {r['release']: float(r['area_rate_mm2_s']) for r in csv.DictReader(stream)
                 if float(r['fraction']) == .5 and r['case'] == 'pair'}
    if [r['release'] for r in records] != list(NAMES):
        raise ValueError('release inventory')
    fig = plt.figure(figsize=(13.5, 6.55), facecolor='white')

    def label(x, y, text, size=11, color=INK, bold=False, align='left'):
        fig.text(x, y, text, ha=align, va='center', color=color, fontsize=size,
                 weight='bold' if bold else 'normal')

    label(.037, .927, 'All three remaining releases clear the 1% test', 21, bold=True)
    label(.037, .852, 'Keeping the signs around each outline narrows the bounds on the error in '
          'estimated slowing. The readings stay the same.', 12, MUTED)
    for x, color, text, width in ((.038, PRIOR, 'Earlier bound', 2.6),
                                  (.235, TEAL, 'New bound', 4.6),
                                  (.419, INK, 'Range of 5 checks', 2.5),
                                  (.663, RED, '1% limits', 1.6)):
        fig.add_artist(Line2D([x, x+.039], [.766]*2, color=color, transform=fig.transFigure,
            lw=width, ls='--' if color == RED else '-', solid_capstyle='butt',
            marker='o' if color == INK else ('' if color == RED else '|'),
            markersize=4.6 if color == INK else 11, markeredgewidth=1.7))
        label(x+.05, .766, text)
    center = dict(bold=True, align='center')
    label(.037, .665, 'At an 8 mm gap', bold=True)
    label(.402, .665, 'Error as a share of the slowing', **center)
    label(.747, .665, 'New bounds', **center)
    label(.915, .665, 'Initial area rate', **center)

    bottom, height = .225, .398
    ax = fig.add_axes([.162, bottom, .48, height])
    ax.set(xlim=(-1.36, 1.36), ylim=(0., 3.), yticks=[], xticks=[-1., -.5, 0., .5, 1.],
           xticklabels=['−1%', '−0.5%', '0', '+0.5%', '+1%'])
    ax.axvspan(-1., 1., color='#edf6f5')
    for x in (-.5, 0., .5):
        ax.axvline(x, color='#a3b4b9' if x == 0 else '#d6e5e7', lw=1.)
    for x in (-1., 1.):
        ax.axvline(x, color=RED, lw=1.25, ls='--')
    for i in range(4):
        y = bottom+height*i/3
        fig.add_artist(Line2D([.036, .966], [y, y], transform=fig.transFigure,
                              color='#d3e0e3', lw=.9))
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=7, labelcolor=MUTED, labelsize=11)
    for j, r in enumerate(records):
        y = 2.5-j
        mark = bottom+height*y/3
        name = r['release']
        old, new, direct = [(float(r[k+'_low']), float(r[k+'_high']))
                            for k in ('old', 'new', 'direct')]
        if not (r['previous'] == 'inconclusive' and r['current'] == 'sufficient' and
                old[0] <= new[0] <= direct[0] <= direct[1] <= new[1] <= old[1]):
            raise ValueError('changed limits')
        label(.037, mark, NAMES[name], 12, bold=True)
        label(.747, mark, endpoints(*new), 11.4, TEAL, **center)
        rate = rates[name]
        label(.915, mark+.021, f'{rate:+.3f} mm²/s'.replace('-', '−'), 11.5, **center)
        label(.915, mark-.025, 'growing' if rate > 0 else 'shrinking', 10.5, MUTED, align='center')
        for pair, offset, color, lw in ((old, .19, PRIOR, 2.6), (new, -.02, TEAL, 4.6),
                                        (direct, -.23, INK, 2.5)):
            ax.plot(pair, [y+offset]*2, color=color, lw=lw, solid_capstyle='butt',
                    marker='o' if color == INK else '|', markersize=4 if color == INK else 11,
                    markeredgewidth=1.6)
    label(.037, .103, 'Negative errors underestimate the slowing. Positive errors overestimate it. '
          'Core area can grow even when the partner slows its growth.', 11.2, MUTED)
    label(.037, .051, 'Exact readings on known outlines at release. One aligned 0.5 mm grid, '
          'any shift, common width from 0 to 0.5 mm and a fixed 0.5 mm correction.', 10.6, MUTED)
    fig.savefig(destination, dpi=144)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
