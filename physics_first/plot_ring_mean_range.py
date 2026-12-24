"""Show the enclosed signed errors, with a closer look at the tightest margin."""
import argparse
import csv
import math
from pathlib import Path

import matplotlib.pyplot as plt

from .plot_ring_map import INK, MUTED, TEAL, GOLD, RED


def plot(folder: Path, destination: Path):
    with (folder/'comparison.csv').open() as f:
        rows = list(csv.DictReader(f))
    with (folder/'checks.csv').open() as f:
        data = [float(r['observed_pct']) for r in csv.DictReader(f) if r['release'] == 'gap_low']
    if len(data) != 16 or [r['decision'] for r in rows] != ['sufficient']*3:
        raise ValueError('check measurement inventory and decisions')
    fig = plt.figure(figsize=(11.7, 6.25))

    def label(x, y, text, size=11, color=INK, bold=False, align='left'):
        fig.text(x, y, text, fontsize=size, color=color, weight='bold' if bold else 'normal',
                 ha=align, va='center')

    label(.048, .924, 'Every grid position fits within 1% at all three gaps', 19.5, bold=True)
    label(.048, .845, 'Each velocity reading averages a square up to 0.5 mm wide. '
          'The reconstruction uses that width and the same 16 readings.', 11.1, MUTED)
    label(.048, .737, 'Error in the estimated slowing', 13.4, bold=True)
    label(.553, .737, 'Closer view at the 7 mm gap', 13.4, bold=True)
    left = fig.add_axes([.114, .289, .37, .375])
    right = fig.add_axes([.571, .289, .36, .375])
    for ax in (left, right):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=8, labelcolor=MUTED, labelsize=10.3)
        ax.axvspan(-1., 1., color='#edf6f3')
        ax.axvline(1., color=RED, lw=1.1, ls='--')
    left.set(xlim=(-1.10, 1.10), ylim=(-.5, 2.5), yticks=[2, 1, 0],
             yticklabels=['7 mm', '8 mm', '9 mm'], xticks=[-1., -.5, 0, .5, 1.],
             xticklabels=['−1%', '−0.5%', '0', '+0.5%', '+1%'])
    left.axvline(-1., color=RED, lw=1.1, ls='--')
    left.axvline(0., color='#b1c8c7', lw=1.)
    for i, r in enumerate(rows):
        lo, hi = float(r['low_lower']), float(r['high_upper'])
        left.plot([lo, hi], [2-i]*2, lw=12, color=TEAL, solid_capstyle='butt')
        left.scatter(float(r['base']), 2-i, s=50, color='white', edgecolor=INK, zorder=3)
        where = [.78, .19, -.72][i]
        left.text(where, 2-i, ['Overestimate', 'Either sign', 'Underestimate'][i],
                  ha='right' if i == 0 else 'left', va='center', color=INK, fontsize=10.3)
    right.set(xlim=(.872, 1.009), ylim=(-.1, 1.04), yticks=[], xticks=[.88, .91, .94, .97, 1.],
              xticklabels=['0.88%', '0.91%', '0.94%', '0.97%', '1%'])
    r = rows[0]
    lo, hi = float(r['low_lower']), float(r['high_upper'])
    right.plot([lo, hi], [.694]*2, lw=13, color=TEAL, solid_capstyle='butt')
    for x, rnd in ((lo, math.floor), (hi, math.ceil)):
        right.text(x, .81, f'{rnd(x*1e5)/1e5:.5f}%', fontsize=10, ha='center',
                   color=TEAL, weight='bold')
    right.scatter(float(r['base']), .694, s=58, color='white', edgecolor=INK, zorder=3)
    right.annotate('', xy=(hi, .694), xytext=(1, .694),
                   arrowprops=dict(arrowstyle='<->', color=GOLD, lw=1.6, shrinkA=0, shrinkB=0))
    right.scatter(data, [.24]*len(data), marker='|', s=160, color=INK, linewidths=1.7)
    right.text(.937, .405, '16 earlier measurements', color=INK, ha='center', fontsize=10.7)
    right.text(1.003, .24, '1% limit', rotation=90, ha='center', va='center', fontsize=9.3, color=RED)
    label(.048, .149, 'Green bars include all translations, square widths and numerical allowances. '
          'White circles show the ideal map.', 11, MUTED)
    label(.048, .069, 'The 7 mm case leaves only 0.01785 percentage points for any additional error.',
          12, GOLD, True)
    fig.savefig(destination, dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
