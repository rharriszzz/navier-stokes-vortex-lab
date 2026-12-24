"""Plot signed errors from the 24 releases and fractions held out of calibration."""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt

INK = '#102f46'
MUTED = '#465f70'
TEAL = '#006861'
RED = '#b43e24'
GOLD = '#a4570e'
LABELS = ('Circulation −10%', 'Circulation +10%', 'Core 1.8 mm', 'Core 2.2 mm',
          'Gap 7 mm', 'Gap 9 mm', 'Tilt 25°', 'Tilt 35°')


def plot(folder: Path, destination: Path):
    with (folder/'comparison.csv').open() as stream:
        rows = {(r['release'], float(r['fraction'])): r for r in csv.DictReader(stream)
                if r['role'] == 'transfer'}
    keys = [k+'_'+level for k in ('gamma', 'core', 'gap', 'tilt') for level in ('low', 'high')]
    if len(rows) != 24 or [k for k, r in rows.items() if r['decision'] != 'pass'] != [('gap_low', .75)]:
        raise ValueError('unexpected map decisions')
    fig = plt.figure(figsize=(12.4, 8.0))

    def label(x, y, text, size=11, color=INK, bold=False, ha='left'):
        fig.text(x, y, text, ha=ha, va='center', color=color, fontsize=size,
                 weight='bold' if bold else 'normal')

    label(.04, .941, 'One velocity map captured the slowing to within 1% in 23 of 24 tests',
          19, bold=True)
    label(.04, .882, 'Eight releases, each measured at three shares of the original circulation. '
          'The shaded band marks the 1% target.', 11.5, MUTED)
    label(.04, .796, 'Change from nominal', 11, bold=True)
    bottom, height = .335, .42
    for i, name in enumerate(LABELS):
        label(.04, bottom+height*(7.5-i)/8, name, 10.8, bold=i == 4)
    for col, fraction in enumerate((.25, .5, .75)):
        left, width = .21+.255*col, .237
        color = TEAL if col == 1 else INK
        title = '50%   •   primary' if col == 1 else f'{fraction:.0%}'
        label(left+width/2, .796, title, 13, color, True, 'center')
        ax = fig.add_axes([left, bottom, width, height])
        ax.set(ylim=(-.5, 7.5), xlim=(-1.55, 1.55), yticks=[])
        ax.axvspan(-1, 1, color='#e7f4f1')
        ax.axvline(0, color='#718994', lw=1)
        for x in (-1, 1):
            ax.axvline(x, color='#9cbeb8', lw=1, ls='--')
        for y in (1.5, 3.5, 5.5):
            ax.axhline(y, color='#cedfe2', lw=1)
        ax.set_xticks([-1, 0, 1], ['−1%', '0', '+1%'])
        ax.tick_params(axis='x', length=0, pad=6, labelcolor=MUTED, labelsize=10)
        ax.spines[:].set_visible(False)
        for i, key in enumerate(keys):
            row = rows[key, fraction]
            x = float(row['pct'])
            y = 7-i
            fail = row['decision'] == 'fail'
            ink = RED if fail else color
            shape = 'D' if fail else 'o'
            ax.plot([0, x], [y, y], color=ink, lw=2, alpha=.55)
            ax.scatter(x, y, s=64, marker=shape, color=ink, edgecolor='white', zorder=3)
            number = f'{x:+.3f}%'.replace('-', '−') if row['sign_pct'] != 'unresolved' else '≈ 0%'
            right = x < .05
            ax.text(.145 if right else -.145, y, number, color=ink, va='center',
                    ha='left' if right else 'right', fontsize=10.4,
                    weight='bold' if fail or col == 1 else 'normal')
    label(.04, .238, 'Negative values mean too little slowing, positive values too much. '
          '≈ 0% marks an unresolved direction of error.', 10.7, MUTED)
    fig.add_artist(plt.Line2D([.04, .956], [.198, .198], color='#cedfe2'))
    r = rows['gap_low', .75]
    label(.04, .15, 'Why the 7 mm gap missed at 75%', 13.2, RED, True)
    label(.04, .099, f'Using full area rates already overstated the slowing by {float(r["calibration_pct"]):.3f}%. '
          f'Using velocity alone added {float(r["omission_pct"]):.3f} percentage points.', 11.4)
    label(.04, .05, 'Initial rates in a constant-density model with known outlines. '
          'Numerical sensitivity is below 0.0033 percentage points.', 10.5, MUTED)
    fig.savefig(destination, dpi=145)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
