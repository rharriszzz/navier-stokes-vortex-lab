"""R326. Signed contributions to the initial pressure rate on one transect."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from .plot_isobar_budget import COLD, GRAY, INK, LINE, MID, WARM


def plot(source: Path, output: Path):
    grid = json.loads((source/'controls.json').read_text())['grids'][-1]
    n = grid['n']
    with (source/'phases.csv').open() as stream:
        rows = [row for row in csv.DictReader(stream) if int(row['n']) == n]
    if n != 256 or [int(row['phase']) for row in rows] != list(range(n)):
        raise ValueError('expected finest transect')

    def field(name):
        a = np.array([float(row[name]) for row in rows])
        stats = grid['stats'][name]
        if not np.allclose([a.min(), a.max(), np.sqrt(np.mean(a*a))],
                           [stats['minimum'], stats['maximum'], stats['rms']], atol=0, rtol=1.e-12):
            raise ValueError(name)
        return np.r_[a, a[0]]

    ref, diff, total, dx, dy = map(field, ('reference', 'transport', 'centered',
                                           'transport_x', 'transport_y'))
    np.testing.assert_allclose(ref+diff, total, rtol=0, atol=1.e-10)
    np.testing.assert_allclose(dx+dy, diff, rtol=0, atol=1.e-10)
    x = np.linspace(0, 10, n+1)
    fig = plt.figure(figsize=(12, 7.4), facecolor='white')

    def text(x, y, label, size=11, color=GRAY, weight='normal'):
        fig.text(x, y, label, fontsize=size, color=color, weight=weight)

    def key(y, name, label, color, style='-'):
        fig.add_artist(plt.Line2D([.683, .724], [y+.006]*2, color=color, lw=2.6, ls=style))
        text(.738, y, label, 11, color, 'bold')
        text(.738, y-.044, f"{grid['stats'][name]['rms']:.2f} Pa/s RMS", 12, INK)

    text(.043, .925, 'What centered transport adds to the pressure reading', 21, INK, 'bold')
    text(.043, .87, 'Water at 101,325 Pa    /    Identical cell averages    /    256 × 256 cells    /    Section at y = 0', 12)
    upper = fig.add_axes([.086, .518, .553, .258])
    lower = fig.add_axes([.086, .140, .553, .24])
    for ax, label in ((upper, 'Inferred pressure rate  (Pa/s)'),
                      (lower, 'Transport error by direction  (Pa/s)')):
        ax.spines[:].set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(color=LINE, lw=.7)
        ax.set_xticks(np.linspace(0, 10, 5))
        ax.set_xlim(0, 10)
        ax.tick_params(length=0, pad=7, colors=GRAY)
        ax.axhline(0, color=GRAY, lw=1.05)
        ax.set_title(label, loc='left', pad=13, weight='bold', color=INK)

    dashed = (0, (5, 2))
    upper.plot(x, total, color=INK, lw=2.5)
    upper.plot(x, diff, color=WARM, lw=2.2, ls=dashed)
    upper.plot(x, ref, color=COLD, lw=2.3)
    upper.set_xticklabels(['22 °C', '20 °C', '18 °C', '20 °C', '22 °C'])
    key(.756, 'centered', 'Centered transport', INK)
    key(.649, 'transport', 'Added by the flux error', WARM, dashed)
    key(.542, 'reference', 'Exact motion of the means', COLD)
    lower.plot(x, dy, color=MID, lw=2.5)
    lower.plot(x, dx, color=GRAY, lw=2.25, ls=dashed)
    lower.set_xlabel('Horizontal position  (cm)', color=GRAY, labelpad=8)
    key(.338, 'transport_y', 'Vertical contribution', MID)
    key(.225, 'transport_x', 'Horizontal contribution', GRAY, dashed)
    text(.043, .028, 'Physical pressure stays constant. Add the signed rates at each position before taking the RMS.', 11, GRAY)
    fig.savefig(output, dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.source, args.output)
