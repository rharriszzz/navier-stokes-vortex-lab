"""R390. Show the common flight direction and separate the two responses."""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Arc, Circle
import numpy as np

from .plot_ring_map import INK, MUTED, RED, TEAL

BLUE = '#236392'
LINE = '#c9d9df'


def arrow(ax, start, end, color, width=1.8, scale=14):
    ax.annotate('', xy=end, xytext=start, arrowprops=dict(arrowstyle='-|>', mutation_scale=scale,
                shrinkA=0, shrinkB=0, color=color, lw=width))


def diagram(ax):
    ax.set_xlim(-2.7, 2.95)
    ax.set_ylim(-1.94, 2.12)
    ax.set_aspect('equal')
    ax.axis('off')
    radial = np.array([np.sqrt(.75), -.5])
    flight = np.array([.5, np.sqrt(.75)])
    coord = np.linspace(-2.6, 2.6, 2)
    ax.plot(*(radial[:, None]*coord), color=MUTED, lw=1.4, ls=(0, (4, 3)))
    ax.plot(0, 0, 'o', ms=5, color=INK)
    ax.plot([0, 0], [0, 1.98], lw=1.1, ls=(0, (3, 3)), color=MUTED)
    ax.add_patch(Arc((0, 0), 2.2, 2.2, theta1=60, theta2=90, color=MUTED, lw=1.4))
    ax.text(.36, 1.37, '30°', fontsize=11.8, color=MUTED, ha='center')
    arrow(ax, (0, 0), flight*2.18, INK, 2.5, 19)
    ax.text(1.21, 1.84, 'Flight', weight='bold', color=INK, size=13.2, va='center')
    ax.text(-.06, -.27, 'Ring center', ha='center', va='top', color=MUTED, size=11)
    for side, label, color, fill in [(1, 'Facing', TEAL, '#dcf3ed'), (-1, 'Far', BLUE, '#e4f0f6')]:
        center = radial*side*1.98
        ax.add_patch(Circle(center, .47, edgecolor=color, facecolor=fill, lw=1.8, zorder=3))
        theta = -side*np.linspace(.26*np.pi, 1.98*np.pi, 80)
        loop = center[:, None]+.287*np.vstack((np.cos(theta), np.sin(theta)))
        ax.plot(*loop[:, :-3], color=color, lw=1.7, zorder=4)
        arrow(ax, loop[:, -6], loop[:, -1], color, 1.6, 12)
        ax.text(center[0], center[1]-.59, label, color=color, fontsize=12.6, weight='bold',
                va='top', ha='center')
        start = center+flight*.61
        arrow(ax, start, start+flight*.65, INK, 1.7, 12)
    p = np.array([-2.21, -1.50])
    for v, name in [(np.array([1, 0]), 'x'), (np.array([0, 1]), 'z')]:
        arrow(ax, p, p+.63*v, MUTED, 1.35, 12)
        ax.text(*(p+.81*v), name, color=MUTED, fontsize=11, ha='center', va='center')


def chart(ax, rows):
    ax.set_xlim(-3.3, 5.86)
    ax.set_ylim(-.24, 4.)
    ax.spines[:].set_visible(False)
    ax.set_yticks([])
    ax.set_xticks([-3, -2, -1, 0, 1, 2, 3, 4, 5],
                  ['−3%', '−2%', '−1%', '0', '+1%', '+2%', '+3%', '+4%', '+5%'])
    ax.tick_params(axis='x', colors=MUTED, length=0, labelsize=10.6, pad=8)
    ax.axvline(0, color=INK, lw=1.4, ls=(0, (3, 3)))
    ax.axhline(1.86, color=LINE, lw=1.)
    ax.text(0, 4.14, 'Prediction', ha='center', color=INK, size=11.3, weight='bold')
    for j, axis in enumerate(('x', 'z')):
        top = 3.3-2.04*j
        ax.text(-3.3, top+.42, 'Horizontal shift' if j == 0 else 'Vertical shift',
                ha='left', color=INK, size=11.9, weight='bold')
        for s, name in enumerate(('facing', 'far')):
            g = [r for r in rows if r['side'] == name and int(r['d'+axis+'_um']) != 0]
            v = np.array([100*(float(r['ratio'])-1) for r in g])
            lo = min(100*(float(r['low_ratio'])-1) for r in g)
            hi = max(100*(float(r['high_ratio'])-1) for r in g)
            if len(g) != 20 or (lo <= 0 if not s else hi >= 0):
                raise ValueError('review side interpretation')
            y = top-.73*s
            c = TEAL if not s else BLUE
            ax.plot([lo, hi], [y, y], color=c, lw=1.5)
            ax.plot([lo, hi], [y, y], '|', color=c, ms=12, mew=1.6)
            ax.plot([v.min(), v.max()], [y, y], color=c, lw=8.2, solid_capstyle='butt')
            ax.text(-.25 if not s else .25, y, name.title(), va='center',
                    size=11.6, color=c, weight='bold', ha='right' if not s else 'left')


def plot(folder: Path, destination: Path):
    with (folder/'sections.csv').open() as f:
        rows = [r for r in csv.DictReader(f) if r['first'] == '0']
    fig = plt.figure(figsize=(15.8, 8.36), facecolor='white')

    def label(x, y, s, size=12., c=INK, bold=False):
        fig.text(x, y, s, color=c, va='center', fontsize=size,
                 weight='bold' if bold else 'normal')

    def line(x, y, u, v):
        fig.add_artist(Line2D([x, u], [y, v], lw=1., color=LINE, transform=fig.transFigure))

    label(.04, .936, 'The direction of flight predicts which way the estimate shifts', 21.5, bold=True)
    label(.04, .872, 'For the same 1 µm tracing shift, the flow response is stronger than predicted '
          'on the facing side and weaker on the far side.', 13, MUTED)
    line(.04, .82, .96, .82)
    line(.483, .153, .483, .775)
    label(.04, .755, 'One ring in cross section', 15.6, bold=True)
    label(.04, .697, 'Opposite swirl, same direction of flight', 11.9, MUTED)
    diagram(fig.add_axes([.046, .224, .395, .435]))
    label(.04, .191, 'At this tilt, 1 µm up projects 0.866 µm along flight.', 11.5, INK, True)
    label(.516, .755, 'Measured change relative to the prediction', 15.6, bold=True)
    label(.516, .697, 'Positive means a larger change in outward flow.', 11.9, MUTED)
    chart(fig.add_axes([.527, .286, .425, .327]), rows)
    label(.516, .191, 'All 80 single shifts agree in sign with the prediction.', 11.5, INK, True)
    line(.04, .135, .96, .135)
    label(.04, .087, 'The diagram shows the 30° tilt with enlarged cores. Each thick bar spans '
          '20 central changes. Thin lines include the fourfold numerical allowance.', 11.2, MUTED)
    label(.04, .044, 'The percentages refer to the predicted change in flow from moving a trace. '
          'The 1% goal for slowing uses a different denominator.', 11.2, MUTED)
    fig.savefig(destination, dpi=132, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
