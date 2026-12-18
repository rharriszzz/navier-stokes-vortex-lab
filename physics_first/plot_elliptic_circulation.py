"""Map R307 sign reversals using only the archived patch integrals."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
import numpy as np

INK, MUTED, GRID = '#132F42', '#486173', '#DCE6EC'
GROWTH, DECAY = '#C74714', '#006884'


def plot(source: Path, output: Path) -> None:
    report = json.loads((source/'controls.json').read_text())
    if report['stop'] != 'static comparison complete':
        raise ValueError('incomplete comparison')
    rows = {(row['angle_deg'], row['method']): row for row in report['cases']
            if row['h_m'] == .0003125}
    fig, axes = plt.subplots(2, 2, figsize=(11.6, 8.65), facecolor='white')
    fig.subplots_adjust(left=.11, right=.965, bottom=.134, top=.781, wspace=.14, hspace=.32)
    fig.text(.055, .929, 'Where the grid gets the direction of change wrong',
             color=INK, size=21, weight='bold')
    fig.text(.055, .88, 'Circulation in patches moving with the water   /   '
             '0.3125 mm squares   /   Both vortices turn counterclockwise',
             color=MUTED, size=12)
    labels = [(GRID, 'Correct sign'), (GROWTH, 'False growth'), (DECAY, 'False decay')]
    palette = ListedColormap([color for color, _ in labels])
    fig.legend(handles=[Patch(color=c, label=t) for c, t in labels], loc='upper left',
               bbox_to_anchor=(.046, .872), ncol=3, frameon=False, fontsize=11, labelcolor=INK)
    with np.load(source/'core.npz') as arrays:
        for r, angle in enumerate([22.5, -22.5]):
            for col, method in enumerate(['R301', 'R302']):
                row = rows[angle, method]
                ax = axes[r, col]
                prefix = row['prefix']
                def field(name):
                    return arrays[prefix+name]
                d = field('diffusion')/field('gamma')
                m = (field(method)+field('outward')+field('stress'))/field('gamma')
                if min(abs(d).min(), abs(m).min()) <= report['sign_limit_per_s']:
                    raise ValueError('unresolved patch in map')
                growth = (d < 0) & (m > 0)
                decay = (d > 0) & (m < 0)
                counts = row['counts']
                if (growth.sum(), decay.sum()) != (counts['false_growth'], counts['false_decay']):
                    raise ValueError('stored sign counts disagree')
                h = row['h_m']*1000
                side = round(70/h)
                pixels = np.full((side, side), np.nan)
                pixels[field('j'), field('i')] = growth + 2*decay
                ax.imshow(pixels, origin='lower', extent=(-35, 35, -35, 35), cmap=palette,
                          vmin=0, vmax=2, interpolation='nearest')
                ax.set(xlim=(-10, 10), ylim=(-5.75, 5.75), xticks=[-8, -4, 0, 4, 8], yticks=[-4, 0, 4])
                ax.spines[['top', 'right']].set_visible(False)
                for side_name in ('bottom', 'left'):
                    ax.spines[side_name].set_color('#B4C5CE')
                ax.tick_params(colors=MUTED, labelsize=9, length=3)
                if r == 1:
                    ax.set_xlabel('x (mm)', color=MUTED)
                if col == 0:
                    ax.set_ylabel('y (mm)', color=MUTED)
                tilt = '+22.5°' if angle > 0 else '−22.5°'
                name = 'One interval' if col == 0 else 'Two intervals'
                ax.set_title(f'{tilt}    {name}', loc='left', fontsize=12, color=INK,
                             weight='bold', pad=9)
                ax.set_title(f'{counts["wrong"]} of {len(d):,} wrong', loc='right', fontsize=11,
                             color=MUTED, pad=9)
    fig.text(.055, .035, 'Each map shows the positive core at or above 10% of central vorticity. '
             'The moving boundary flux is evaluated exactly.', color=MUTED, size=11)
    fig.savefig(output, dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.source, args.output)
