"""Map the initial sign boundary, then magnify the strip through the peak."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

INK = '#142f48'
SLATE = '#435e73'
TEAL = '#08796d'
RUST = '#b24b24'
MINT = '#c5eee4'
PEACH = '#fbe0d2'


def plot(folder, destination):
    def key(row):
        return int(float(row['gap_mm'])), row['case']

    with (folder/'shares.csv').open() as stream:
        rates = {key(row): row for row in csv.DictReader(stream) if float(row['fraction']) == .5}
    with (folder/'budgets.csv').open() as stream:
        centers = {key(row): 2*np.array([float(row['center_x']), float(row['center_y'])])
                   for row in csv.DictReader(stream) if row['origin'] == 'peak'
                   and row['resolution'] == 'fine' and float(row['fraction']) == .5}
    curves = {(key(row), row['curve']): np.asarray(row['xy_mm'])
              for row in json.loads((folder/'curves.json').read_text())
              if row['origin'] == 'peak' and row['fraction'] == .5}

    fig = plt.figure(figsize=(12, 7.6))
    fig.text(.05, .928, 'Just over half the marked area gains rotation at both gaps',
             fontsize=20, color=INK, weight='bold')
    fig.text(.05, .874, 'Facing section at release   /   Each outline holds half the original circulation. '
             'The ring travels upward in this view.', fontsize=11.5, color=SLATE)
    positions = [.193, .5, .807]
    for cx, (k, label) in zip(positions, [((8, 'isolated'), 'Alone'), ((8, 'pair'), '8 mm gap'),
                                            ((9, 'pair'), '9 mm gap')]):
        row = rates[k]
        rim, line = (curves[k, name]-centers[k] for name in ('rim', 'zero'))
        x, y = line.T
        fig.text(cx, .79, label, ha='center', fontsize=15, color=INK, weight='bold')
        ax = fig.add_axes([cx-.146, .405, .292, .368])
        ax.set(aspect='equal', xlim=(-1.79, 1.79), ylim=(-1.79, 1.79))
        ax.axis('off')
        clip, = ax.fill(*rim.T, color=RUST, lw=0)
        # Extend the cut beyond its contacts so no short slivers are omitted.
        ax.fill_between(np.r_[-2, x, 2], np.r_[y[0], y, y[-1]], 2,
                        color=TEAL, lw=0, clip_path=clip)
        ax.plot(x, y, color='white', lw=1.6)
        ax.text(0, .79, f"{float(row['area_share']):.2%}", color='white',
                size=19, ha='center', va='center', weight='bold')
        ax.text(0, .43, 'gains rotation', color='white', ha='center', size=11)
        ax.text(0, -.6, 'loses rotation', color='white', ha='center', size=11)
        fig.text(cx, .365, f"Teal holds {float(row['flux_share']):.2%} of the swirl",
                 color=TEAL, fontsize=11.5, ha='center', weight='bold')

        zoom = fig.add_axes([cx-.13, .095, .26, .144])
        zoom.fill_between(x, y, .15, color=MINT)
        zoom.fill_between(x, -.15, y, color=PEACH)
        zoom.plot(x, y, color=INK, lw=1.4)
        zoom.axhline(0, color=SLATE, ls=(0, (2, 3)), lw=.85)
        zoom.scatter([0], [0], s=14, c=INK, edgecolors='white', linewidths=.65, zorder=4)
        zoom.set(xlim=(-1.55, 1.55), ylim=(-.14, .14), xticks=[-1, 0, 1],
                 yticks=[-.1, 0, .1] if cx == positions[0] else [])
        zoom.spines[:].set_visible(False)
        zoom.tick_params(length=0, colors=SLATE, pad=4, labelsize=10)
    fig.text(.05, .269, 'A closer look at the dividing line', color=INK, fontsize=13, weight='bold')
    fig.text(.397, .269, 'At 9 mm the peak (dot) sits just below the line, where rotation falls.',
             color=SLATE, fontsize=11.5)
    fig.text(.5, .023, 'Distance from the peak in mm    /    Radially outward to the right, forward up. '
             'The lower plots stretch the vertical scale.', ha='center', color=SLATE, fontsize=10.5)
    fig.savefig(destination, dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
