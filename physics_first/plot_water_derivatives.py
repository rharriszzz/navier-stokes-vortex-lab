"""R331. Show repacked minus direct at both scales, from the archive alone."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt

from .plot_isobar_budget import COLD, GRAY, INK, LINE, MID, WARM


def plot(source: Path, output: Path):
    control = json.loads((source/'controls.json').read_text())
    with (source/'phases.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    phases = [int(r['phase']) for r in rows]
    old = [float(r['original_change'])*1.e6 for r in rows]
    new = [float(r['change'])*1.e6 for r in rows]
    bad = [k for k, p in enumerate(old) if abs(p) >= 10]
    if (phases != list(range(128)) or bad != [62, 66] or control['limit_Pa'] != 1.e-5
            or not control['passed'] or not -0.25 < min(new) == new[0] or max(new) >= .05
            or not -14 < min(old) == old[62] == old[66] or max(old) > 11):
        raise ValueError('unexpected archive or plot range')

    fig = plt.figure(figsize=(12, 7.4), facecolor='white')

    def label(x, y, message, size=11, color=GRAY, weight='normal', align='left'):
        fig.text(x, y, message, color=color, fontsize=size, weight=weight, ha=align)

    label(.046, .929, 'How much does rounding before subtraction change pressure?', 18, INK, 'bold')
    label(.046, .875, 'Repacked minus direct in µPa across the same 128 phases. Only the four midpoint derivatives change.', 12)

    def panel(y, values, bounds, ticks, color):
        ax = fig.add_axes([.093, y, .855, .244])
        ax.spines[:].set_visible(False)
        ax.set(xlim=(-1, 128), ylim=bounds, yticks=ticks,
               xticks=[0, 16, 32, 48, 64, 80, 96, 112, 127])
        ax.tick_params(length=0, pad=7, colors=GRAY)
        ax.axhline(0, color=GRAY, lw=1)
        for k, value in enumerate(values):
            c = WARM if k in bad else color
            ax.vlines(k, 0, value, color=c, lw=1.6)
            ax.plot(k, value, 'o', ms=6 if k in bad else 3.5, color=c)
        return ax

    label(.046, .788, 'Production routine', 14, INK, 'bold')
    label(.948, .788, 'Two phases cross the ±10 µPa limits', 11.5, WARM, 'bold', 'right')
    top = panel(.509, old, (-14.5, 11.5), [-10, -5, 0, 5, 10], COLD)
    top.axhspan(-10, 10, color='#f1f6f8', zorder=-2)
    for y in (-10, 10):
        top.axhline(y, color=GRAY, lw=1, ls=(0, (5, 4)))
    top.text(69, -13.05, f'−{abs(old[62]):.3f} µPa at 62 and 66', color=WARM, weight='bold', fontsize=11)

    label(.046, .389, 'Independent derivatives', 14, INK, 'bold')
    label(.948, .389, 'Expanded vertical scale  •  All 128 pass', 11.5, MID, 'bold', 'right')
    bottom = panel(.119, new, (-.295, .064), [-.25, -.20, -.15, -.10, -.05, 0, .05], MID)
    bottom.set_axisbelow(True)
    bottom.grid(axis='y', lw=.6, color=LINE)
    bottom.text(64, .022, f'−{abs(new[62]):.3f} µPa at 62 and 66', ha='center',
                color=WARM, weight='bold', fontsize=10.8)
    bottom.plot(0, new[0], 'o', color=MID, ms=6)
    bottom.text(2, -.278, f'−{abs(new[0]):.3f} µPa at phase 0', color=MID, weight='bold', fontsize=10.5)
    bottom.set_xlabel('Phase index along the wave', labelpad=9, color=GRAY, fontsize=11)
    fig.savefig(output, dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.source, args.output)
