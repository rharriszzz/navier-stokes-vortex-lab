"""R317. Show the exact work and the four cut transfers for the two-face example."""
import argparse
from fractions import Fraction as F
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

INK, GRAY, GRID = '#102f42', '#435d70', '#9cb2bf'
TEAL, RUST = '#007569', '#ae3f12'


def signed(x):
    return ('+' if x > 0 else '−' if x < 0 else '')+str(abs(x))


def arrow(ax, start, end, color):
    ax.annotate('', xy=end, xytext=start, arrowprops=dict(
        arrowstyle='-|>', mutation_scale=18, color=color, lw=2.6, shrinkA=0, shrinkB=0))


def plot(report, output):
    pair = report['Q']['fields']['pair']
    u, v = map(F, pair['power']['momentum'])
    rates = {(x, y): F(c) for x, y, c in pair['map']['cells']}
    fig = plt.figure(figsize=(12, 6.8))
    fig.text(.055, .913, 'How kinetic energy moves between four cells',
             color=INK, size=21, weight='bold')
    fig.text(.055, .852, 'Two nonzero face velocities   •   Correction alone   •   Dimensionless rates at one instant',
             color=GRAY, size=12)
    axes = []
    for i, heading in enumerate(('Work on each velocity component', 'Energy crossing cell boundaries')):
        x0 = .055+.482*i
        fig.text(x0, .755, heading, size=14, color=INK, weight='bold')
        ax = fig.add_axes([x0+.052, .175, .30, .53])
        axes.append(ax)
        ax.set(xlim=(4.48, 6.52), ylim=(4.48, 6.52), aspect='equal')
        ax.axis('off')
        for x in (5, 6):
            for y in (5, 6):
                rate = rates.get((x, y), F(0)) if i else 0
                fill = '#ddf4ef' if rate > 0 else '#feeedf' if rate < 0 else '#f5f8fa'
                ax.add_patch(Rectangle((x-.5, y-.5), 1, 1, fc=fill, ec=GRID, lw=1.1))
                if i:
                    color = TEAL if rate > 0 else RUST if rate < 0 else GRAY
                    ax.text(x, y, signed(rate), ha='center', va='center', size=15,
                            color=color, weight='bold')

    left, right = axes
    arrow(left, (5.5, 5), (5.82, 5), RUST)
    arrow(left, (5, 5.5), (5, 6.14), TEAL)
    left.scatter([5, 5.5], [5.5, 5], color=[TEAL, RUST], s=48, zorder=4)
    for x, y, label, color in ((5.11, 5.89, f'v = 2\n{signed(v)}', TEAL),
                               (5.65, 4.74, f'u = 1\n{signed(u)}', RUST)):
        left.text(x, y, label, va='center', ha='left', color=color, size=13, weight='bold')
    left.text(5, 5, 'Shared\ncell', color=GRAY, ha='center', va='center', size=12)
    for axis, key in enumerate(('kx', 'ky')):
        for x, y, value in pair['map'][key]:
            amount = F(value)
            dx, dy = 1-axis, axis
            center = (x+dx/2, y+dy/2)
            a, b = (1, -1) if amount < 0 else (-1, 1)
            ends = [(center[0]+s*.255*dx, center[1]+s*.255*dy) for s in (a, b)]
            arrow(right, *ends, INK)
            right.text(center[0]+.09*dy, center[1]+.09*dx, str(abs(amount)),
                       color=INK, ha='left' if axis else 'center',
                       va='center' if axis else 'bottom', size=11.5, weight='bold',
                       bbox=dict(facecolor='white', edgecolor='none', pad=1.5))
    fig.text(.055, .102, 'Each face shares its work equally with its two cells.', color=INK, size=11.5)
    fig.text(.055, .058, 'The two shares in the lower left cancel.', color=GRAY, size=11)
    fig.text(.537, .102, 'The arrows show two paths carrying equal power.', color=INK, size=11.5)
    fig.text(.537, .058, 'Each cell gains what enters minus what leaves.', color=GRAY, size=11)
    fig.savefig(output, dpi=130, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('controls', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.output.exists():
        parser.error('output exists')
    plot(json.loads(args.controls.read_text()), args.output)
