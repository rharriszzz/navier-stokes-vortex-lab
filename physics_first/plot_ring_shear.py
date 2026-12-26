"""Show the geometry and the limiting signed R382 comparison from the saved tables."""
import argparse
import csv
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch

from .plot_ring_map import INK, MUTED, RED, TEAL

PALE = '#d0dfe5'


def diagram(ax, shared):
    """At the right rim a clockwise tangent points down. Use a visible negative k."""
    k = -.68
    g = k if shared else 0.
    ax.set(xlim=(-1.72, 1.72), ylim=(-1.31, 1.31), aspect='equal')
    ax.axis('off')
    t = np.linspace(0., 2*np.pi, 401)
    z = .9*np.sin(t)
    x = .9*np.cos(t)+g*z
    ax.fill(x, z, fc='#e7f3f3')
    for a in np.arange(-2.4, 2.41, .4):
        y = np.array([-1.3, 1.3])
        ax.plot(a+g*y, y, lw=.82, color=PALE)
        ax.axhline(a, lw=.82, color=PALE)
    ax.plot(x, z, lw=1.8, color=INK)
    y = np.array([-1.15, .98])
    ax.plot(.9+g*y, y, dashes=(3, 2), lw=1.5, color=MUTED)
    for shear, color in [(0., '#8296a2'), (k, TEAL if shared else RED)]:
        ax.add_patch(FancyArrowPatch((.9, 0), (.9-.94*shear, -.94), arrowstyle='-|>',
                     color=color, linewidth=2.8, mutation_scale=17, shrinkA=0, shrinkB=0,
                     zorder=4))
    ax.scatter([.9], [0], s=38, color=INK, zorder=5, lw=0)


def signed(x, digits):
    return f'{x:+.{digits}f}'.replace('-', '−')


def chart(ax, limit, baseline, endpoints):
    ax.set(xlim=(-1.08*limit, 1.08*limit), ylim=(-1.002, -.956))
    ax.set_xticks([-limit, 0, limit], [signed(-limit, 4), '0', signed(limit, 4)])
    ax.set_yticks([-1, -.99, -.98, -.97, -.96],
                  [f'−{y:.2f}%' for y in [1, .99, .98, .97, .96]])
    ax.set_xlabel('Horizontal shear  (parts per million)', color=INK, labelpad=12, fontsize=11)
    ax.set_axisbelow(True)
    ax.spines[:].set_visible(False)
    ax.tick_params(axis='both', length=0, labelsize=10, colors=MUTED, pad=7)
    ax.grid(axis='y', lw=.8, color=PALE)
    ax.axhline(-1, color=MUTED, lw=1.2, dashes=(3, 3))
    ax.axvline(0, color=PALE, lw=.9)
    ax.plot([-limit, limit], [baseline]*2, color=TEAL, lw=2.4)
    ax.plot([-limit, limit], endpoints, color=RED, lw=2.4)
    ax.scatter([-limit, limit], endpoints, color=RED, s=50, zorder=4)
    ax.scatter([0], [baseline], color=INK, s=42, zorder=5)
    ax.text(-limit, baseline+.0016, f'Whole measurement\n{signed(baseline, 5)}%',
            va='bottom', ha='left', color=TEAL, weight='bold', fontsize=10.8, linespacing=1.3)
    ax.text(.14*limit, -.9632, 'Velocities only', color=RED, ha='right', fontsize=11, weight='bold')
    ax.annotate('', (.46*limit, baseline+.46*(endpoints[1]-baseline)+.0007),
                (.16*limit, -.963), arrowprops=dict(arrowstyle='-', lw=1.05, color=RED,
                                                     connectionstyle='arc3,rad=-.24'))
    for i, x in enumerate([-limit, limit]):
        ax.text(x, endpoints[i]+(.0017 if i else -.0017), signed(endpoints[i], 5)+'%',
                color=RED, weight='bold', fontsize=11, va='bottom' if i else 'top',
                ha='right' if i else 'left')
    ax.text(limit, -.9988, 'Lower accuracy limit', ha='right', va='bottom', fontsize=10, color=MUTED)


def plot(folder: Path, destination: Path) -> None:
    def rows(name):
        with (folder/(name+'.csv')).open() as stream:
            return list(csv.DictReader(stream))

    samples = rows('summary')
    if len(samples) != 10 or not all(r['outcome'] == 'sufficient' for r in samples):
        raise ValueError('review unresolved shear bounds')
    first = min(samples, key=lambda r: F(r['sufficient_k']))
    b = F(first['sufficient_k'])
    limit = float(10**6*b)
    baseline = float(first['pct'])
    shifts = {(F(r['k']), r['model']): float(r['points']) for r in rows('shifts')
              if r['case'] == first['case'] and r['width_mm'] == first['width_mm']
              and r['origin'] == 'peak' and r['method'] == 'fine' and r['step'] == 'bound'}
    endpoints = [baseline+shifts[k, 'velocity'] for k in [-b, b]]
    if not (first['case'] == 'lower' and first['width_mm'] == '0.0' and
            -1 < endpoints[0] < baseline < endpoints[1] < -.956 and
            all(abs(shifts[k, 'shared']) < 1e-8 for k in [-b, b])):
        raise ValueError('review signed example and chart limits')
    fig = plt.figure(figsize=(14, 8), facecolor='white')

    def text(x, y, label, size=11, color=INK, bold=False, align='left'):
        fig.text(x, y, label, ha=align, va='center', color=color, fontsize=size,
                 weight='bold' if bold else 'normal')

    def line(x1, y1, x2, y2):
        fig.add_artist(Line2D([x1, x2], [y1, y2], color=PALE, lw=1., transform=fig.transFigure))

    text(.04, .931, 'Why a shared shear preserves the flow across an outline', 22, INK, True)
    text(.04, .872, 'Two vortex rings at release     /     9 mm gap     /     Known outlines and a '
         '0.500 mm grid', 12, MUTED)
    line(.04, .826, .96, .826)
    line(.504, .788, .504, .183)
    text(.04, .764, 'Follow a downward velocity on the facing side', 14, INK, True)
    text(.04, .709, 'Gray shows the original arrow. The sketch exaggerates the shear.', 10.6, MUTED)
    for x, shared in [(.146, False), (.389, True)]:
        color = TEAL if shared else RED
        text(x, .63, 'Whole measurement' if shared else 'Velocities only', 12, color, True, 'center')
        diagram(fig.add_axes([x-.108, .286, .216, .306]), shared)
        text(x, .245, 'The arrow stays tangent.' if shared else 'The arrow points outward.',
             10.9, color, True, 'center')
    text(.269, .192, 'The dashed line follows the tangent at the black dot.', 10.5, MUTED,
         align='center')
    text(.536, .764, 'Error in the estimated initial slowing', 14, INK, True)
    text(.536, .709, 'Point readings at the lower placement leave the least room.', 10.6, MUTED)
    chart(fig.add_axes([.608, .282, .337, .365]), limit, baseline, endpoints)
    line(.04, .136, .96, .136)
    text(.04, .073, f'±{limit:.4f} ppm', 15, RED, True)
    text(.180, .073, 'suffices for all ten readings with velocity shear alone.', 11.3, INK, True)
    text(.96, .073, 'The chart shows central estimates.', 10.6, MUTED, align='right')
    fig.savefig(destination, dpi=150, metadata={'Software': 'navier-stokes-vortex-lab'})
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
