"""R319. Compare a density jump and smooth translation at uniform pressure."""
import argparse
from fractions import Fraction
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np

INK = '#142f42'
GRAY = '#415d6b'
LIGHT = '#dce5e9'
LOSS = '#1968a2'
GAIN = '#b64224'
GREEN = '#087866'


def column(ax, row):
    ax.set(xlim=(-1.45, 3.36), ylim=(0, 3.95))
    ax.axis('off')
    for i, r in enumerate((1, 2, 1)):
        ax.add_patch(Rectangle((i, 2.67), 1, .8, fc=('#e4edf1' if r == 1 else '#a6c4d3'),
                               ec='white', lw=2))
        ax.text(i+.5, 3.07, f'ρ = {r}', ha='center', va='center', color=INK, fontsize=13)
    for i, amount in enumerate(('1', '9/8', '9/8', '1')):
        ax.arrow(i-.25, 2.66, .5, 0, width=.025, head_width=.14, head_length=.1,
                 color=INK, length_includes_head=True)
        ax.text(i, 2.42, amount, ha='center', va='top', color=INK, weight='bold', fontsize=12)
    ax.text(-.43, 3.07, 'Density', ha='right', va='center', color=GRAY, fontsize=11)
    ax.text(-.43, 2.38, 'Flux / p₀', ha='right', va='center', color=GRAY, fontsize=11)
    for j, label in enumerate(('Original', 'Mean pressure')):
        y = 1.06-.77*j
        ax.text(-.13, y+.38, label, ha='right', va='center', fontsize=11, color=INK)
        for i, value in enumerate((row[-1], row[0], row[1])):
            excess = Fraction(value) if j == 0 else Fraction(0)
            tint = LOSS if excess < 0 else GAIN
            ax.add_patch(Rectangle((i, y), 1, .77, fc=tint if excess else '#e3f1ee',
                                   ec='white', lw=2))
            text = ('+' if excess > 0 else '')+str(excess).replace('-', '−')
            ax.text(i+.5, y+.38, text, ha='center', va='center', weight='bold',
                    color='white' if excess else GREEN, fontsize=14)


def plot(folder: Path, output: Path):
    results = json.loads((folder/'controls.json').read_text())
    fig = plt.figure(figsize=(13.4, 5.45), facecolor='white')
    fig.text(.036, .90, 'The original flux transfers excess energy at uniform pressure',
             color=INK, weight='bold', fontsize=20)
    fig.text(.036, .83, 'Pressure and velocity are uniform. Each cell should have zero internal '
             'power after advection. The errors cancel over the grid.', color=GRAY, fontsize=12)
    fig.add_artist(plt.Line2D([.475]*2, [.08, .75], transform=fig.transFigure, color=LIGHT))
    fig.text(.036, .708, 'A dense column moving right', color=INK, weight='bold', fontsize=14)
    fig.text(.036, .65, 'Unit speed and spacing. Arrows show the original pressure flux.',
             color=GRAY, fontsize=10.5)
    column(fig.add_axes([.026, .115, .438, .545]), results['exact']['column']['row_over_p0'])
    fig.text(.036, .073, 'Rows give excess internal power per volume divided by p₀.',
             color=GRAY, fontsize=10.5)

    fig.text(.517, .708, 'Smooth translation on a 128 × 128 grid',
             color=INK, weight='bold', fontsize=14)
    fig.text(.517, .65, 'Excess internal power per volume divided by p₀, along y = 0',
             color=GRAY, fontsize=10.5)
    ax = fig.add_axes([.557, .206, .401, .381])
    with np.load(folder/'sources.npz') as fields:
        source = fields['translation_128_source'][0]
        split = fields['translation_128_split'][0]
    x = np.linspace(0, 2*np.pi, len(source)+1)
    a = 1.e5*np.r_[source, source[0]]
    for sign, color in ((1, GAIN), (-1, LOSS)):
        ax.fill_between(x, a, 0, where=sign*a >= 0, interpolate=True,
                        color=color, alpha=.12, lw=0)
        line, = ax.plot(x, a, color=color, lw=2.3)
        line.set_clip_path(Rectangle((0, 0), 2*np.pi, sign*5.6, transform=ax.transData))
    ax.plot(x, 1.e5*np.r_[split, split[0]], color=GREEN, lw=2, ls='--')
    ax.set(xlim=(0, 2*np.pi), ylim=(-5.6, 5.6))
    ax.set_xticks(np.arange(5)*np.pi/2, ['0', 'π/2', 'π', '3π/2', '2π'])
    ax.text(1.043, -.101, 'x', transform=ax.transAxes, color=GRAY, style='italic')
    ax.set_yticks([-5, -2.5, 0, 2.5, 5])
    ax.text(-.095, 1.013, '×10⁻⁵', transform=ax.transAxes, color=GRAY)
    ax.tick_params(length=0, colors=GRAY, pad=7)
    ax.spines[:].set_visible(False)
    ax.grid(axis='y', color=LIGHT)
    ax.set_axisbelow(True)
    for left, color, name in ((.523, LOSS, 'Original loss'), (.65, GAIN, 'Original gain'),
                              (.78, GREEN, 'Mean pressure')):
        fig.add_artist(plt.Line2D([left, left+.026], [.082]*2, transform=fig.transFigure,
                                  color=color, lw=2.3, ls='--' if color == GREEN else '-'))
        fig.text(left+.033, .073, name, color=INK, fontsize=10.5)
    with output.open('xb') as f:
        fig.savefig(f, format='png', dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.output)
