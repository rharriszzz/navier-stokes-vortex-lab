"""R318. Plot the exact column example and the 128² smooth measurements."""
import argparse
from fractions import Fraction
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle
import numpy as np

INK = '#162f42'
GRAY = '#455e6d'
BLUE = '#17669b'
RED = '#b83c23'
SCALE = LinearSegmentedColormap.from_list('thermal', [BLUE, '#faf9f4', RED])
RULES = ('R301', 'R301_plus_Q')


def example(ax, rows):
    ax.set(xlim=(-2.2, 5.1), ylim=(-.3, 4.75))
    ax.axis('off')
    for i in range(5):
        ax.text(i+.5, 4.28, ('−2', '−1', '0', '+1', '+2')[i], ha='center', color=GRAY)
        ax.add_patch(Rectangle((i, 3.04), 1, .99, fc='#e8eff3', ec='white', lw=2))
        dy = .56 if i == 2 else 0.
        ax.arrow(i+.21, 3.54-dy/2, .58, dy, head_length=.16, head_width=.17,
                 width=.034, length_includes_head=True, color=INK)
    for j, label in enumerate(('R301', 'R301 + Q', 'Matched')):
        y = 2-j
        ax.text(-.25, y+.5, label, ha='right', va='center', color=INK, weight='bold')
        row = rows[RULES[j]] if j < 2 else ['0']*5
        for i, part in enumerate(row):
            value = float(Fraction(part))
            label = ('+' if value > 0 else '')+part.replace('-', '−')
            bg = '#e1f0eb' if j == 2 else SCALE(.5+value*1.3)
            ax.add_patch(Rectangle((i, y), 1, 1, fc=bg, ec='white', lw=2))
            ax.text(i+.5, y+.5, label, color='white' if abs(value) >= .25 else INK,
                    ha='center', va='center', weight='bold' if value else 'normal')
    ax.text(-.25, 4.28, 'Column', ha='right', color=GRAY)
    ax.text(-.25, 3.54, 'Velocity', ha='right', va='center', color=INK)


def plot(folder: Path, output: Path):
    report = json.loads((folder/'controls.json').read_text())
    fig = plt.figure(figsize=(14, 5.5), facecolor='white')
    fig.text(.032, .905, 'The grid cools some cells and heats others', color=INK,
             fontsize=21, weight='bold')
    fig.text(.032, .843, 'Excess internal power density in dimensionless units.  '
             'No compression occurs. The errors sum to zero on each grid.', color=GRAY, fontsize=12)
    fig.text(.032, .72, 'One column of upward motion', color=INK, fontsize=14, weight='bold')
    fig.text(.032, .662, 'The whole row travels right at unit speed.', color=GRAY, fontsize=11)
    example(fig.add_axes([.023, .15, .378, .48]), report['column'])
    fig.text(.032, .071, 'Matching the kinetic flux removes the error for both rules.',
             color=GRAY, fontsize=10)
    fig.add_artist(plt.Line2D([.42, .42], [.08, .76], transform=fig.transFigure, color='#d6dfe3'))
    fig.text(.45, .72, 'Two smooth waves on a 128 × 128 grid', color=INK,
             fontsize=14, weight='bold')
    with np.load(folder/'sources.npz') as fields:
        for rule, left, title in zip(RULES, (.45, .719), ('R301', 'R301 + Q')):
            a = fields[rule+'_128']
            ax = fig.add_axes([left, .18, .236, .402])
            im = ax.imshow(a, origin='lower', vmin=-.075, vmax=.075,
                           cmap=SCALE, interpolation='nearest')
            ax.set_axis_off()
            ax.set_title(f'{title}    RMS {np.sqrt(np.mean(a*a)):.4f}', color=INK, fontsize=11)
    bar = fig.colorbar(im, cax=fig.add_axes([.541, .104, .322, .025]), orientation='horizontal')
    bar.set_ticks([-.075, 0, .075], labels=['−0.075   Cooling', '0', 'Heating   +0.075'])
    bar.outline.set_visible(False)
    bar.ax.tick_params(length=0, colors=GRAY, labelsize=10, pad=6)
    with output.open('xb') as f:
        fig.savefig(f, format='png', dpi=155)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.output)
