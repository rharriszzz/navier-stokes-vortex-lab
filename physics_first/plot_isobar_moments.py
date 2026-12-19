"""Show the excess mass per unit speed and its two contributions to torque."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from .plot_isobar_budget import COLD, GRAY, INK, LINE, MID, WARM


def plot(source: Path, output: Path):
    water = json.loads(source.read_text())['water']
    base = water['coupled']['horizontal']
    ref = water['centered']['horizontal']
    shifts = water['shifts']
    extra = [(a-b)*1.e9 for a, b in zip(base['cross'], ref['cross'])]
    torque = base['torque']*1.e9
    u, v = water['speeds']
    expected = [water['h']**2*u*v*z*1.e9 for z in water['sums']]
    if (max(abs(a-b) for a, b in zip(extra, expected)) > 1.e-10 or
            abs(extra[0]-extra[1]-torque) > 1.e-10 or torque >= 0 or ref['torque']):
        raise ValueError('signed torque contributions')

    fig = plt.figure(figsize=(12.8, 6.6), facecolor='white')

    def label(x, y, text, size=11, color=GRAY, weight='normal', align='left'):
        fig.text(x, y, text, color=color, fontsize=size, weight=weight, ha=align)

    label(.04, .915, 'Uniform motion produces a false torque', 22, INK, 'bold')
    label(.04, .852, f'Water moves at {u*100:g} cm/s right and '
          f'{v*100:g} cm/s up. Each cell is 1 cm wide. Pressure and velocity stay constant at this instant.', 12)
    fig.add_artist(plt.Line2D([.5]*2, [.16, .79], transform=fig.transFigure, color=LINE))
    label(.04, .755, 'Seven faces carry extra mass', 15, INK, 'bold')
    label(.04, .7, 'Mass flux divided by speed, above the mean density  (g/m³)')
    ax = fig.add_axes([.05, .184, .404, .47])
    ax.set(xlim=(0, 4), ylim=(0, 3), aspect='equal')
    ax.set_axis_off()
    for x in range(4):
        for y in range(3):
            temp, color = {(1, 1): (18, COLD), (2, 1): (20, MID)}.get((x, y), (22, WARM))
            ax.add_patch(Rectangle((x, y), 1, 1, facecolor=color, alpha=.12, lw=0))
            ax.add_patch(Rectangle((x, y), 1, 1, fill=False, edgecolor=LINE))
            ax.text(x+.5, y+.5, f'{temp} °C', ha='center', va='center', color=color,
                    weight='bold' if temp != 22 else 'normal', fontsize=12 if temp != 22 else 10)
    for x, y, key, color in [(1, 1.5, 'CA', COLD), (2, 1.5, 'AB', COLD), (3, 1.5, 'BC', COLD),
                             (1.5, 1, 'CA', WARM), (2.5, 1, 'BC', WARM),
                             (1.5, 2, 'CA', WARM), (2.5, 2, 'BC', WARM)]:
        dx, dy = (0, .45) if color == COLD else (.45, 0)
        ax.plot([x-dx, x+dx], [y-dy, y+dy], color=color, lw=2)
        ax.text(x, y+.24 if dy else y, f'{1000*shifts[key]:.2f}', color='white', weight='bold', fontsize=10,
                ha='center', va='center', bbox=dict(boxstyle='round,pad=.24', fc=color, ec='none'))

    label(.54, .755, 'The two turning effects differ', 15, INK, 'bold')
    label(.54, .70, 'Additional torque per metre of depth  (nN)')
    for i, (text, color, value) in enumerate(zip(
            ['Vertical momentum moving right', 'Horizontal momentum moving up'],
            [COLD, WARM], extra)):
        y = .609-i*.16
        label(.54, y, text, 11.5, INK)
        label(.95, y, ('+' if not i else '−')+f'{value:.2f}', 13, color, 'bold', 'right')
        fig.add_artist(Rectangle((.54, y-.068), .41*value/max(extra), .041,
                                 color=color, transform=fig.transFigure))
    fig.add_artist(plt.Line2D([.54, .95], [.32]*2, transform=fig.transFigure, color=LINE))
    label(.54, .25, 'Net clockwise torque', 14, INK, 'bold')
    label(.95, .25, f'−{abs(torque):.2f}', 16, WARM, 'bold', 'right')
    label(.54, .185, 'The centered control gives zero net torque.')
    fig.add_artist(plt.Line2D([.04, .96], [.126]*2, transform=fig.transFigure, color=LINE))
    label(.04, .052, 'Exchange the axes and the torque reverses. Reverse both velocities and it stays the same.',
          13, INK, 'bold')
    with output.open('xb') as f:
        fig.savefig(f, format='png', dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.source, args.output)
