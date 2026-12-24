"""Show where the two measurements are taken and how much the contrast misses."""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse
import numpy as np

INK = '#122f46'
MUTED = '#425d71'
SEA = '#00736f'
OCHRE = '#995310'
GOLD = '#f5bd60'
BLUE = '#255c98'


def plot(folder: Path, destination: Path):
    with (folder/'comparison.csv').open() as stream:
        rows = [r for r in csv.DictReader(stream)
                if r['quantity'] == 'area_rate_mm2_s' and float(r['fraction']) == .5]
    if [float(r['gap_mm']) for r in rows] != [8., 9.] or not all(
            r['sign_bias'] == 'positive' and r['sign_contrast'] == 'negative' for r in rows):
        raise ValueError('expected two resolved underestimates')
    fig = plt.figure(figsize=(11.6, 7.4))

    def label(x, y, text, size=11, color=INK, weight='normal', ha='left'):
        fig.text(x, y, text, color=color, fontsize=size, va='center', ha=ha, weight=weight)

    label(.045, .938, 'The far side also feels the other ring', 23, weight='bold')
    label(.045, .882, 'The partner reduces the initial growth rate of the half-circulation area on both sides.',
          12, MUTED)
    # Projection along z of the two circular centerlines at the closer gap.
    view = fig.add_axes([.034, .506, .411, .31])
    view.set(xlim=(-38, 34), ylim=(-19, 19), aspect='equal')
    view.axis('off')
    radius = 15*np.cos(np.pi/6)
    for side, color in [(-1, BLUE), (1, '#9bb0bf')]:
        center = side*(4+radius)
        view.add_patch(Ellipse((center, 0), 2*radius, 30, fill=False, lw=5, edgecolor=color))
        view.text(center, 0, 'Left ring' if side < 0 else 'Partner',
                  ha='center', va='center', color=MUTED, fontsize=11)
    for x, name, color, offset in [(-4-2*radius, 'Far', OCHRE, -1), (-4, 'Facing', SEA, 1)]:
        view.scatter(x, 0, s=165, color=color, edgecolor='white', lw=2, zorder=4)
        view.annotate(name, (x, 0), xytext=(x+offset*3, 16), color=color, fontsize=12,
                      weight='bold', ha='center', va='bottom',
                      arrowprops=dict(arrowstyle='-', color=color, lw=1.6, shrinkB=8))
    label(.228, .492, 'View from above at an 8 mm gap', 10, MUTED, ha='center')

    label(.495, .795, 'Initial area rate (mm²/s)', 14, weight='bold')
    for x, row in zip((.79, .922), rows):
        label(x, .731, f"{float(row['gap_mm']):.0f} mm gap", 11, MUTED, 'bold', 'right')
    for i, (field, title, color) in enumerate([('isolated_facing', 'Isolated ring', INK),
                                               ('far', 'Far side', OCHRE), ('facing', 'Facing side', SEA)]):
        y = .672-i*.065
        label(.495, y, title, 12, color, 'bold')
        for x, row in zip((.79, .922), rows):
            label(x, y, f'{float(row[field]):+.3f}'.replace('-', '−'), 13, color, ha='right')
    label(.495, .482, 'Positive means spreading. Negative means shrinking.', 10, MUTED)

    label(.045, .393, 'How much of the slowing can we see by comparing opposite sides?', 15, weight='bold')
    label(.045, .337, 'Reduction in area rate relative to isolation (mm²/s)', 11, MUTED)
    ax = fig.add_axes([.147, .122, .685, .188])
    ax.set(xlim=(0, 10.5), ylim=(-.55, 1.55))
    ax.axis('off')
    for y, row in zip((1, 0), rows):
        captured, missed, total = -float(row['contrast']), float(row['bias']), -float(row['effect'])
        ax.barh(y, captured, height=.62, color=SEA)
        ax.barh(y, missed, height=.62, left=captured, color=GOLD)
        ax.text(-.25, y, f"{float(row['gap_mm']):.0f} mm gap", ha='right', va='center',
                fontsize=11, color=INK, weight='bold')
        ax.text(.22, y, f'{captured:.3f} of {total:.3f}', va='center', color='white',
                weight='bold', fontsize=12)
        ax.text(total+.14, y, f"{-float(row['relative_pct']):.2f}% missed", color=OCHRE,
                va='center', weight='bold', fontsize=11)
    label(.045, .065, 'The gold segment is the slowing on the far side. Using that side as the baseline subtracts it away.',
          11, MUTED)
    fig.savefig(destination, dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
