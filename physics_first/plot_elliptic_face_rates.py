"""Compare R309 diagnoses on two adjacent squares, using archived fields only."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import numpy as np

from .plot_elliptic_circulation import GRID, INK, MUTED

PHYSICAL, SAMPLED, GRID_RATE = '#157356', '#006AA6', '#B74A10'
FRAMES = (('minus', -1), ('zero', 0), ('plus', 1))


def read_patches(source: Path):
    """Locate the R308 example and the strongest reversal shared by both estimates."""
    report = json.loads((source/'controls.json').read_text())
    if report['stop'] != 'static comparison complete':
        raise ValueError('incomplete comparison')
    row = next(r for r in report['pooled'] if r['method'] == 'R302' and r['h_m'] == .0003125)
    a, b = report['R308_example'], row['plus']['strongest']['retained']
    h = 1000*row['h_m']
    if (b['angle_deg'], b['x_mm']-a['x_mm'], b['y_mm']-a['y_mm']) != (a['angle_deg'], h, -h):
        raise ValueError('examples are not diagonal neighbors')
    prefix = next(r['prefix'] for r in report['cases'] if r['h_m'] == row['h_m'] and
                  r['angle_deg'] == a['angle_deg'])
    with np.load(source.parent/'r307/core.npz') as core, \
            np.load(source.parent/'r308/translation.npz') as moving, \
            np.load(source/'faces.npz') as face:
        def get(archive, name):
            return archive[prefix+name]

        x, y = ((get(core, k)+.5)*h-35 for k in ('i', 'j'))
        patches = []
        for point in (a, b):
            k, = np.flatnonzero((x == point['x_mm']) & (y == point['y_mm']))
            rates = []
            gamma = get(core, 'gamma')[k]
            for name, sign in FRAMES:
                outward = get(core, 'outward') + sign*get(moving, 'edge')
                true = get(core, 'diffusion')
                sampled = (get(face, 'sampled_advection') + sign*get(face, 'sampled_translation')
                           + get(face, 'sampled_diffusion') + outward)
                grid = get(core, 'R302') + get(core, 'stress') + outward
                if sign:
                    grid = get(moving, name+'_R302') + get(moving, name+'_stress') + outward
                rates.append([true[k]/gamma, sampled[k]/gamma, grid[k]/gamma])
                expected = report['marked'][name] if point is a else None
                if point is b and name == 'plus':
                    expected = b
                if expected:
                    values = [expected[key] for key in ('exact', 'sampled', 'grid')]
                    if not np.allclose(rates[-1], values, rtol=0, atol=1e-12):
                        raise ValueError('signed example differs from archive')
            patches.append((point, np.array(rates).T))
    return patches


def plot(source: Path, output: Path):
    patches = read_patches(source)
    fig = plt.figure(figsize=(12, 6.9), facecolor='white')
    fig.text(.054, .916, 'Two neighboring patches should both gain circulation',
             size=20, weight='bold', color=INK)
    fig.text(.055, .855, 'Tilt −22.5°    /    Each square is 0.3125 mm wide    /    '
             'Only the travel speed changes', size=12, color=MUTED)
    inset = fig.add_axes([.874, .808, .096, .167], aspect='equal', xlim=(0, 2), ylim=(0, 2))
    inset.axis('off')
    for x, y, name in [(0, 1, 'A'), (1, 0, 'B')]:
        inset.add_patch(Rectangle((x, y), 1, 1, facecolor='#E4EDF4', edgecolor=INK, lw=1.4))
        inset.text(x+.5, y+.5, name, size=13, weight='bold', color=INK, ha='center', va='center')

    styles = [(PHYSICAL, 's', 'Physical rate'), (SAMPLED, 'o', 'Grid loop with exact face rates'),
              (GRID_RATE, 'D', 'Grid loop with two-interval rates')]
    fig.legend(handles=[Line2D([], [], color=c, marker=m, label=label, lw=2, ms=7)
                        for c, m, label in styles],
               loc='upper left', bbox_to_anchor=(.045, .821), ncol=3, frameon=False,
               fontsize=11.5, labelcolor=INK, columnspacing=2)
    for col, (point, rates) in enumerate(patches):
        ax = fig.add_axes([.095+.46*col, .205, .397, .465])
        ax.set(xlim=(-.12, 2.79), ylim=(-.026, .074), xticks=range(3),
               xticklabels=['−0.08', '0', '+0.08'], yticks=np.arange(-.02, .071, .02))
        ax.set_title(f'{"AB"[col]}    ({point["x_mm"]:.5f}, {point["y_mm"]:.5f}) mm',
                     loc='left', pad=12, color=INK, weight='bold', size=13)
        ax.set_xlabel('Travel speed (m/s)', color=MUTED, size=11, labelpad=8)
        if not col:
            ax.set_ylabel('Fractional circulation rate (s⁻¹)', color=MUTED, size=11, labelpad=10)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, colors=MUTED, labelsize=10, pad=6)
        ax.set_axisbelow(True)
        ax.grid(axis='y', color=GRID, lw=.9)
        ax.axhspan(-.026, 0, color='#FBF1EB', zorder=-2)
        ax.axhline(0, color=MUTED, lw=1.1)
        for values, (color, marker, _) in zip(rates, styles):
            ax.plot(range(3), values, color=color, lw=2.3, marker=marker, ms=8,
                    markeredgecolor='white', markeredgewidth=1.)
            ax.text(2.11, values[-1], f'{values[-1]:+.5f}'.replace('-', '−'),
                    va='center', color=color, weight='bold', size=11)
    fig.text(.055, .044, 'At +0.08 m/s, exact face rates restore growth in A. '
             'In B, the loop still gives the wrong sign.', size=12, color=INK, weight='bold')
    fig.savefig(output, dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.source, args.output)
