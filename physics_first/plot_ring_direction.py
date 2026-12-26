"""Draw the direction convention and the ten inclusive R381 allowances."""
import argparse
import csv
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle
from matplotlib.path import Path as ArrowPath

from .plot_ring_map import INK, MUTED, RED, TEAL

PALE = '#d6e3e8'


def sketch(ax, sign, name, change):
    """Show just the tangent component at the top of each schematic outline."""
    ax.set(xlim=(-1.36, 1.36), ylim=(-1.40, 1.73), aspect='equal')
    ax.axis('off')
    ax.add_patch(Circle((0, 0), 1, fc='#edf6f6', ec='#7bacab', lw=1.35))
    # Follow the positive loop direction inside each outline.
    phi = np.deg2rad(np.linspace(15, -200, 90))
    arc = .79*np.stack((sign*np.cos(phi), np.sin(phi)), axis=1)
    ax.add_patch(FancyArrowPatch(path=ArrowPath(arc), arrowstyle='-|>', lw=1.9,
                                color=TEAL, mutation_scale=14))
    for target, color in [((sign*.93, 1), TEAL), ((sign*.78, 1+sign*.506), RED)]:
        ax.add_patch(FancyArrowPatch((0, 1), target, arrowstyle='-|>', shrinkA=0,
                     shrinkB=0, mutation_scale=16, color=color, lw=2.6))
    ax.scatter([0], [1], color=INK, lw=0, s=32, zorder=4)
    ax.text(0, -.08, name, color=INK, weight='bold', fontsize=12, ha='center', va='center')
    ax.text(-sign*.2, 1.38, 'Outward' if sign > 0 else 'Inward', fontsize=10.5, color=RED,
            ha='right' if sign > 0 else 'left', va='center', weight='bold')
    text = f'{change:+.6f}'.replace('-', '−')+' mm²/s'
    ax.text(0, -1.31, text, color=INK, fontsize=12, ha='center', weight='bold')


def plot(folder: Path, destination: Path) -> None:
    def table(name):
        with (folder/(name+'.csv')).open() as stream:
            return list(csv.DictReader(stream))

    rows = table('summary')
    if len(rows) != 10 or any(r['outcome'] != 'sufficient' for r in rows):
        raise ValueError('review any unresolved angular allowances before plotting')
    values = [F(r['sufficient_rad'])*10**6 for r in rows]
    index = values.index(min(values))
    lower = rows[index]
    angle = min(values)
    example, = (r for r in table('shifts') if r['case'] == lower['case']
                and r['width_mm'] == lower['width_mm'] and r['test'] == 'bound'
                and F(r['angle']) == angle/10**6 and r['origin'] == 'peak' and r['method'] == 'fine')
    far, facing = (float(example['delta_'+side]) for side in ('far', 'facing'))
    if not (lower['case'] == 'lower' and lower['width_mm'] == '0.0' and far < 0 < facing):
        raise ValueError('review the limiting example')
    fig = plt.figure(figsize=(14, 8.1), facecolor='white')

    def label(x, y, text, size=11, color=INK, bold=False, align='left'):
        fig.text(x, y, text, fontsize=size, color=color, ha=align, va='center',
                 weight='bold' if bold else 'normal')

    def line(x1, x2, y1, y2, color=PALE, width=1.):
        fig.add_artist(Line2D([x1, x2], [y1, y2], color=color, lw=width, transform=fig.transFigure))

    label(.04, .933, 'A small turn mixes circulation into the outward flow', 22, INK, True)
    label(.04, .875, 'How much does a second ring slow spreading?    /    9 mm gap at release'
          '    /    Fixed outlines and 0.500 mm grid', 12, MUTED)
    line(.04, .96, .827, .827)
    line(.477, .477, .79, .193)
    label(.04, .765, 'Why the two changes add', 15, INK, True)
    label(.04, .711, 'Turn both arrows counterclockwise by the same angle.', 10.9, MUTED)
    label(.04, .668, 'The sketch exaggerates the turn of the tangential velocity.', 10.9, MUTED)
    for x, name, color in ((.083, 'Original', TEAL), (.257, 'Reported', RED)):
        line(x, x+.03, .609, .609, color, 2.7)
        label(x+.041, .609, name, 10.6, color, True)
    sketch(fig.add_axes([.052, .321, .183, .25]), -1, 'Far', far)
    sketch(fig.add_axes([.275, .321, .183, .25]), 1, 'Facing', facing)
    label(.255, .289, f'Change in outward flow at +{float(angle):.4f} µrad', 10.4, MUTED, align='center')
    label(.255, .246, 'Point readings at the lower placement', 10.4, MUTED, align='center')
    label(.255, .191, f'Facing minus far rises by about {facing-far:.4f} mm²/s.',
          12, INK, True, 'center')

    label(.511, .765, 'Sufficient bounds in either direction', 15, INK, True)
    label(.511, .711, 'Each bar keeps the estimated initial slowing within 1%.', 10.9, MUTED)
    label(.511, .646, 'Placement', 10, MUTED, True)
    label(.612, .646, 'Width (mm)', 10, MUTED, True)
    label(.819, .646, 'Angle (µrad)', 10, MUTED, True, 'center')
    low, height = .217, .397
    ax = fig.add_axes([.719, low, .18, height])
    ax.set(xlim=(0, 4), ylim=(-.5, 9.5), yticks=[], xticks=range(5))
    ax.set_axisbelow(True)
    ax.set_facecolor('none')
    ax.spines[:].set_visible(False)
    ax.grid(axis='x', color=PALE, lw=.7)
    ax.tick_params(axis='x', labelsize=9.7, labelcolor=MUTED, length=0, pad=6)
    for i, r in enumerate(rows):
        y = 9-i
        pos = low+height*(y+.5)/10
        emphasis = index == i
        color = RED if emphasis else TEAL
        if emphasis:
            fig.add_artist(Rectangle((.504, pos-height/20), .463, height/10,
                           facecolor='#fff0e9', lw=0, transform=fig.transFigure, zorder=-1))
        if not i or r['case'] != rows[i-1]['case']:
            label(.511, pos, r['case'].capitalize(), 10.7, INK, True)
            if i:
                line(.51, .96, pos+height/20, pos+height/20)
        label(.612, pos, {'0.0': 'Point', '0.5': '0.500'}.get(r['width_mm'], r['width_mm']),
              10.6, MUTED)
        ax.barh(y, float(values[i]), height=.39, color=color, lw=0)
        label(.96, pos, f'{float(values[i]):.4f}', 10.7, color, emphasis, 'right')
    line(.04, .96, .138, .138)
    label(.04, .078, f'±{float(angle):.4f} µrad', 16, RED, True)
    label(.185, .078, 'covers all ten modeled readings.', 12, INK, True)
    label(.96, .078, 'Rotating the entire coordinate system leaves the flows unchanged.',
          10.9, MUTED, align='right')
    fig.savefig(destination, dpi=150, metadata={'Software': 'navier-stokes-vortex-lab'})
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
