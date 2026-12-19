"""R333. Show signed cancellation on a face and the separate RMS magnitudes."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt

from .plot_isobar_budget import COLD, GRAY, INK, LINE, WARM

STYLES = [('quadrature', 'One slope sample', WARM, '-'),
          ('temperature', 'Temperature estimate', COLD, '--'),
          ('added', 'Combined error', INK, '-')]


def plot(source: Path, output: Path):
    data = json.loads((source/'controls.json').read_text())
    grids = data['grids']
    with (source/'phases.csv').open() as stream:
        rows = [r for r in csv.DictReader(stream) if int(r['n']) == 256]
    if ([int(r['phase']) for r in rows] != list(range(256))
            or [g['n'] for g in grids] != [64, 128, 256] or 'close' not in data):
        raise ValueError('expected the three complete grids')
    fig = plt.figure(figsize=(12, 8.0), facecolor='white')

    def panel(rect, title):
        ax = fig.add_axes(rect)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=6, colors=GRAY)
        ax.set_axisbelow(True)
        ax.grid(axis='y', color=LINE, lw=.75)
        ax.set_title(title, color=INK, loc='left', fontsize=13, weight='bold', pad=13)
        return ax

    fig.text(.053, .933, 'A temperature error hides part of the false acceleration',
             color=INK, fontsize=19, weight='bold')
    fig.text(.053, .884, 'Water at constant pressure should have zero acceleration. All values show the extra effect of the midpoint formula.',
             color=GRAY, fontsize=11.5)
    wave = panel([.084, .48, .865, .245], 'Vertical acceleration along one wavelength on 256² cells  (m/s²)')
    wave.set(xlim=(0, 256), xticks=range(0, 257, 32), ylim=(-11, 11), yticks=range(-10, 11, 5))
    wave.set_xlabel('Face position in phase intervals', color=GRAY, labelpad=5, fontsize=10.5)
    wave.axhline(0, color=GRAY, lw=.9)
    wave.axvline(96, color=GRAY, lw=1, linestyle=':')
    face = panel([.084, .091, .36, .235], 'At face 96  (m/s²)')
    face.set(ylim=(-3, 11), yticks=[-2, 0, 2, 4, 6, 8, 10], xticks=[0, 1, 2],
             xticklabels=['One sample', 'Temperature', 'Combined'])
    face.axhline(0, color=GRAY, lw=.9)
    rms = panel([.552, .091, .397, .235], 'RMS over both face grids  (m/s²)')
    rms.set(ylim=(0, 8.5), yticks=range(0, 9, 2), xticks=[0, 1, 2],
            xticklabels=['64²', '128²', '256²'])
    box = dict(facecolor='white', edgecolor='none', pad=.6)
    for i, (name, label, color, style) in enumerate(STYLES):
        values = [float(r[name+'_accel_y']) for r in rows]
        at_face = values[95]  # Positive y face joins cell centers 95 and 97.
        if max(map(abs, values)) >= 11 or not -3 < at_face < 11:
            raise ValueError('profile outside plotting range')
        wave.plot(range(257), [values[-1]]+values, style, lw=2.3, color=color, label=label)
        wave.plot(96, at_face, 'o', ms=6.5, color=color, markeredgecolor='white')
        face.bar(i, at_face, width=.58, color=color)
        face.text(i, at_face+(.32 if at_face > 0 else -.25), f'{at_face:+.2f}',
                  va='bottom' if at_face > 0 else 'top', ha='center', color=color, weight='bold', bbox=box)
        for j, grid in enumerate(grids):
            value = grid['stats'][name]['accel']['rms']
            if not 0 <= value < 8:
                raise ValueError('RMS outside plotting range')
            x = j+.267*(i-1)
            rms.bar(x, value, color=color, width=.232)
            rms.text(x, value+.18, f'{value:.2f}', ha='center', va='bottom', color=color, fontsize=9, bbox=box)
    wave.legend(loc='center', ncol=3, bbox_to_anchor=(.5, .82), bbox_transform=fig.transFigure,
                frameon=False, handlelength=3, columnspacing=3.5, fontsize=11.5, labelcolor=INK)
    fig.savefig(output, dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.source, args.output)
