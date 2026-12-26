"""R392. The local prediction can be better resolved than the finite measurement."""
import argparse
import csv
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from .plot_ring_flight import BLUE, LINE
from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_parity import interval


def read(folder, name):
    with (folder/(name+'.csv')).open() as stream:
        return list(csv.DictReader(stream))


def range_for(row, local, scale=1):
    value = F(row['predicted' if local else 'observed'])*scale
    cost = 4*F(row['cost' if local else 'direct'])*scale
    return tuple(map(float, (value, value-cost, value+cost)))


def base(ax, limits, ticks, target, label):
    ax.spines[:].set_visible(False)
    ax.set_xlim(*limits)
    ax.set_xticks(ticks)
    ax.tick_params(axis='x', length=0, colors=MUTED, labelsize=10.7, pad=7)
    ax.set_yticks([])
    for x in ticks:
        if x != target:
            ax.axvline(x, color=LINE, lw=.85, zorder=0)
    ax.axvline(target, color=INK, lw=1.25, ls=(0, (3, 3)), zorder=1)
    ax.text(target, 1.055, label, va='center', ha='center', fontsize=11.2,
            transform=ax.get_xaxis_transform(), color=INK)


def axial(ax, folder):
    rows = [r for r in read(folder, 'vectors') if r['source'] == 'relative' and r['axis'] == 'flight']
    if len(rows) != 10:
        raise ValueError('map count')
    base(ax, (59.795, 60.81), [59.8, 60, 60.2, 60.4, 60.6, 60.8], 60, 'Circular estimate')
    ax.set_ylim(-.68, 9.68)
    for j, r in enumerate(rows):
        y = 9-j
        width = 'Point' if r['width_mm'] == '0.0' else r['width_mm']+' mm'
        ax.text(59.752, y, width, va='center', ha='right', color=MUTED, fontsize=10.9)
        if width == 'Point':
            ax.text(59.46, y, r['case'].title(), va='center', color=INK, fontsize=11.2, weight='bold')
            if j:
                ax.axhline(y+.50, lw=.85, color=LINE, zorder=0)
        interval(ax, *range_for(r, False), y+.163, BLUE, 's')
        interval(ax, *range_for(r, True), y-.163, TEAL, 'o')


def one(ax, folder):
    example, = [r for r in read(folder, 'comparisons') if r['case'] == 'narrow' and
                r['width_mm'] == '0.0' and r['first'] == '6' and r['second'] == '18']
    base(ax, (-.91, .58), [-.8, -.6, -.4, -.2, 0., .2, .4], 0, 'No change')
    ax.set_ylim(-.48, 3.65)
    for local, y, c, symbol, label, msg in [
        (False, 2.45, BLUE, 's', 'Finite move', 'The interval includes zero.'),
        (True, .35, TEAL, 'o', 'Local prediction', 'The interval stays below zero.')]:
        v, lo, hi = range_for(example, local, 1000)
        interval(ax, v, lo, hi, y, c, symbol)
        ax.text(-.87, y+.59, label, va='center', color=c, fontsize=12.2, weight='bold',
                bbox=dict(facecolor='white', edgecolor='none', pad=1.4))
        ax.text(-.87, y-.51, msg, va='center', color=INK, fontsize=11.4,
                bbox=dict(facecolor='white', edgecolor='none', pad=1.5))
        ax.text(.13, y+.59, f'{v:+.3f}'.replace('-', '−'), va='center', fontsize=12.2,
                color=c, weight='bold', bbox=dict(facecolor='white', edgecolor='none', pad=1.4))
    ax.axhline(1.41, lw=1., color=LINE)


def plot(folder: Path, destination: Path):
    fig = plt.figure(figsize=(15.9, 8.85))

    def label(x, y, s, size=12., c=INK, bold=False):
        fig.text(x, y, s, color=c, va='center', fontsize=size, weight='bold' if bold else 'normal')

    def line(x, y, u, v):
        fig.add_artist(Line2D([x, u], [y, v], lw=1., color=LINE, transform=fig.transFigure))

    label(.04, .938, 'The local slope predicts a sign where a finite move remains uncertain',
          20.4, bold=True)
    label(.04, .873, 'The derivative at the original outlines and the response over 1 µm agree '
          'closely. They answer different questions.', 13.1, MUTED)
    line(.04, .818, .96, .818)
    line(.543, .157, .543, .775)
    label(.04, .753, 'Relative response along flight  ·  mm/s', 15.5, bold=True)
    label(.04, .696, '■   From opposite 1 µm moves', 11.8, BLUE, True)
    label(.283, .696, '●   Derivative at zero', 11.8, TEAL, True)
    axial(fig.add_axes([.162, .285, .347, .313]), folder)
    label(.04, .187, 'All ten slopes clear 60 mm/s. Five finite responses do.', 11.6, bold=True)
    label(.573, .753, 'Flow change  ·  10⁻³ mm²/s', 15.5, bold=True)
    label(.573, .696, 'Both outlines move 1 µm right and 1 µm down.', 11.8, MUTED)
    one(fig.add_axes([.58, .285, .375, .313]), folder)
    label(.573, .187, 'Narrow placement with point readings, pair 6 to 18.', 11.6, bold=True)
    line(.04, .139, .96, .139)
    label(.04, .094, 'Bars include four times each numerical allowance. The local prediction '
          'multiplies the derivative by the displacement.', 11.4, MUTED)
    label(.04, .049, 'Its interval describes uncertainty in the derivative. It leaves out any '
          'bending of the response over the move.', 11.4, MUTED)
    fig.savefig(destination, dpi=132, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
