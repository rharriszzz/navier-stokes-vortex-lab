"""R327. Where transporting specific energy reduces each local error."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from .plot_isobar_budget import GRAY, INK, LINE, MID, WARM


def plot(source: Path, output: Path):
    report = json.loads((source/'controls.json').read_text())
    grid = report['grids'][-1]
    n = grid['n']
    with (source/'phases.csv').open() as stream:
        rows = [x for x in csv.DictReader(stream) if int(x['n']) == n]
    if n != 256 or [int(x['phase']) for x in rows] != list(range(n)):
        raise ValueError('expected all 256 phases in order')

    def field(key):
        values = np.array([float(x[key]) for x in rows])
        stats = grid['stats'][key]
        np.testing.assert_allclose([values.min(), values.max(), np.sqrt(np.mean(values**2))],
                                   [stats['minimum'], stats['maximum'], stats['rms']],
                                   rtol=1.e-12, atol=0)
        return values

    fig = plt.figure(figsize=(12, 7.4), facecolor='white')

    def text(x, y, label, size=11, color=GRAY, weight='normal', align='left'):
        fig.text(x, y, label, fontsize=size, color=color, weight=weight, ha=align)

    text(.042, .927, 'Where does carrying energy with mass help?', 22, INK, 'bold')
    text(.042, .868, 'Change in absolute error at one instant   /   256 × 256 cells   /   Water at 101,325 Pa   /   Section at y = 0', 12)
    text(.082, .796, 'Above zero', 11, MID, 'bold')
    text(.19, .796, 'Specific rule is closer', 11, INK)
    text(.398, .796, 'Below zero', 11, WARM, 'bold')
    text(.506, .796, 'Volume rule is closer', 11, INK)
    text(.704, .796, 'RMS error across the square', 12, INK, 'bold')

    x = np.linspace(0, 10, n+1)
    for bottom, key, name, unit, digits in ((.505, 'power', 'Internal energy rate', 'W/m³', 3),
                                             (.15, 'pressure', 'Added pressure rate', 'Pa/s', 3)):
        v, s, change = (field(rule+'_'+key) for rule in ('volume', 'specific', 'change'))
        np.testing.assert_allclose(s-v, change, atol=1.e-9, rtol=0)
        improvement = abs(v)-abs(s)
        counts = grid['comparisons'][key]
        floor = report['floors'][key]
        if (sum(improvement > floor) != counts['smaller']
                or sum(improvement < -floor) != counts['larger']):
            raise ValueError('local comparison')
        y = np.r_[improvement, improvement[0]]
        ax = fig.add_axes([.082, bottom, .57, .225])
        ax.set_xlim(0, 10)
        ax.set_xticks(np.linspace(0, 10, 5))
        ax.set_axisbelow(True)
        ax.grid(color=LINE, lw=.75)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=7, colors=GRAY)
        ax.set_title(f'{name}  ({unit})', loc='left', color=INK, weight='bold', pad=10)
        ax.axhline(0, color=GRAY, lw=1.0)
        for region, color in ((y >= 0, MID), (y < 0, WARM)):
            ax.fill_between(x, 0, y, where=region, interpolate=True, color=color, alpha=.25)
        ax.plot(x, y, color=INK, lw=2.05)
        if key == 'pressure':
            ax.set_xlabel('Horizontal position  (cm)', labelpad=8, color=GRAY)
        else:
            ax.set_xticklabels(['22 °C', '20 °C', '18 °C', '20 °C', '22 °C'])
        for j, label in enumerate(('Volume', 'Specific')):
            height = bottom+.182-.057*j
            rms = grid['stats'][label.lower()+'_'+key]['rms']
            text(.704, height, label, 11)
            text(.95, height, f'{rms:,.{digits}f} {unit}', 12, INK, 'bold', 'right')
        text(.704, bottom+.052, f"Specific closer at {counts['smaller']} of {n} phases", 11, MID, 'bold')
        text(.704, bottom-.001, f"Volume closer at {counts['larger']}   /   Tied at {counts['tied']}", 11, GRAY)

    text(.042, .027, 'At each position, subtract the specific rule’s absolute error from the volume rule’s. Both use exact translation as the reference.', 10.6)
    fig.savefig(output, dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.source, args.output)
