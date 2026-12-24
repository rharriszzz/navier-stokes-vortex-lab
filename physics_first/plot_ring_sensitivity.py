"""Compare matched initial area rates and the peak signs in the nine saved releases."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D


INK = '#132f46'
TEXT = '#496377'
TEAL = '#00766e'
RUST = '#ad431c'
GRID = '#d7e3e9'


def signed(value, digits):
    return f'{value:+.{digits}f}'.replace('-', '−')


def plot(folder, destination):
    with (folder/'rates.csv').open() as stream:
        rows = {(r['release'], r['case']): r for r in csv.DictReader(stream)
                if r['fraction'] == '0.5'}
    controls = json.loads((folder/'controls.json').read_text())
    names = ['Nominal', 'Circulation −10%', 'Circulation +10%', 'Core 1.8 mm',
             'Core 2.2 mm', 'Gap 7 mm', 'Gap 9 mm', 'Tilt 25°', 'Tilt 35°']
    fig = plt.figure(figsize=(12.6, 8.2))

    def label(x, y, text, color=INK, size=11, weight='normal', ha='left'):
        fig.text(x, y, text, ha=ha, va='center', fontsize=size, color=color, weight=weight)

    def rule(y, color=GRID):
        fig.add_artist(Line2D([.043, .957], [y, y], transform=fig.transFigure, color=color, lw=.85))

    label(.043, .941, 'A partner slows spreading in all nine releases', size=22, weight='bold')
    label(.043, .886, 'Area enclosing half the original circulation at the facing section   •   Initial rates in mm²/s',
          TEXT, 12)
    label(.043, .803, 'Release', weight='bold')
    label(.241, .803, 'Pair', weight='bold')
    label(.559, .803, 'Pair minus single', TEXT, weight='bold', ha='center')
    label(.728, .803, 'Single', TEXT, weight='bold')
    label(.957, .803, 'Paired peak (s⁻¹)', weight='bold', ha='right')
    rule(.774)
    bottom, height = .185, .585
    ax = fig.add_axes([.213, bottom, .583, height])
    ax.set(xlim=(-5.9, 10.7), ylim=(8.5, -.5), yticks=[], xticks=range(-4, 11, 2))
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, colors=TEXT, labelsize=10, pad=6)
    ax.axvspan(-5.9, 0, color='#eef8f6')
    ax.axvline(0, color='#60788b', lw=1.1)
    for i in (0, 2, 4, 6):
        rule(bottom+height*(8-i)/9)
    for i, (key, name) in enumerate(zip(controls['geometry'], names, strict=True)):
        y = bottom + height*(8.5-i)/9
        label(.043, y, name, weight='bold' if i == 0 else 'normal')
        pair, single, change = [float(rows[key, mode]['area_rate_mm2_s'])
                                for mode in ('pair', 'isolated', 'difference')]
        peak = controls['peaks'][key]['pair']['saved_peak_s']
        color = TEAL if pair < 0 else RUST
        ax.annotate('', xy=(pair, i), xytext=(single, i),
                    arrowprops=dict(arrowstyle='-|>', color='#95acbc', lw=1.8,
                                    shrinkA=5, shrinkB=6, mutation_scale=14))
        ax.scatter(single, i, s=66, color='white', edgecolors=TEXT, lw=1.7, zorder=3)
        ax.scatter(pair, i, s=75, color=color, zorder=3)
        ax.text(pair-.29 if pair < 0 else pair+.62, i, signed(pair, 2), color=color,
                weight='bold', fontsize=11, va='center', ha='right' if pair < 0 else 'left',
                bbox=dict(facecolor='#eef8f6' if pair < 0 else 'white', edgecolor='none', pad=2))
        ax.text(single+.28, i, signed(single, 2), color=TEXT, va='center', fontsize=10.5)
        ax.text(3.95, i, signed(change, 2), color=TEXT, va='center', ha='center', fontsize=10.5,
                bbox=dict(facecolor='white', edgecolor='none', pad=3))
        label(.931, y, signed(peak, 3), INK, 11, ha='right')
    rule(.184)
    label(.043, .104, 'Left of zero', TEAL, weight='bold')
    label(.162, .104, 'The area starts shrinking. On the other side it grows more slowly than in isolation.', TEXT)
    label(.043, .055, 'Each variation changes one setting. Tilt is per ring. Peak values give the fractional change in local rotation per second.',
          TEXT, 10)
    fig.savefig(destination, dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
