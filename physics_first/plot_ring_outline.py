"""Explain the two translations and show the lower point reading with strict limits."""
import argparse
import csv
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, FancyArrowPatch

from .plot_ring_map import GOLD, INK, MUTED, TEAL

PALE = '#d4e1e5'
GREY = '#748e9d'
SHIFTS = [('Down', 0, -1), ('Left', -1, 0), ('No shift', 0, 0), ('Right', 1, 0), ('Up', 0, 1)]


def example(folder: Path):
    def selected(name, model):
        with (folder/(name+'.csv')).open() as stream:
            rows = csv.DictReader(stream)
            return {(int(r['dx_um']), int(r['dz_um'])): r for r in rows
                    if r['case'] == 'lower' and r['width_mm'] == '0.0' and
                    r['model'] == model and r.get('margin', 'lower') == 'lower'}

    shared = selected('summary', 'shared')
    result = selected('summary', 'paired')
    margins = selected('conditions', 'paired')
    if len(shared) != 5 or len({r['pct'] for r in shared.values()}) != 1:
        raise ValueError('review shared translation')
    data = []
    for label, x, z in SHIFTS:
        r, m = result[x, z], margins[x, z]
        center, left, right = [F(m[k]) for k in ('center', 'low', 'high')]
        lo, hi = 4*left-3*center-1, 4*right-3*center-1
        if not (-1.018 < lo < center-1 < hi < -.936 and
                (r['decision'] == 'pass') == (lo > -1)):
            raise ValueError('review interval range and verdict')
        data.append((label, float(center-1), float(lo), float(hi), r['decision']))
    return data


def schematic(ax, shared):
    """A magnified translation. Each arrow belongs to its original grid node."""
    ax.set(xlim=(-2.35, 2.35), ylim=(-1.49, 1.30), aspect='equal')
    ax.axis('off')
    dz = -.52
    move = dz if shared else 0.
    color = TEAL if shared else GOLD
    for i in range(-5, 6):
        ax.axvline(.4*i, lw=.85, color=PALE)
    for i in range(-4, 5):
        ax.axhline(.4*i+move, lw=.85, color=PALE)
    for x, sign in [(-1., -1), (1., 1)]:
        ax.add_patch(Circle((x, 0.), .70, fill=False, ec=GREY, lw=1.4, linestyle=(0, (3, 2))))
        ax.add_patch(Circle((x, dz), .70, fill=False, ec=color, lw=2.35))
        ax.plot(x, 0, 'o', color=GREY, ms=4)
        ax.annotate('', (x, dz-.035), (x, .02),
                    arrowprops=dict(arrowstyle='-|>', mutation_scale=14, lw=1.9, color=color))
        for sense in (-1, 1):
            px = x+.6*sense
            ax.scatter([px], [move], s=16, color=INK, zorder=4)
            ax.add_patch(FancyArrowPatch((px, move), (px, move-.37*sense*sign),
                         arrowstyle='-|>', lw=1.8, mutation_scale=13, color=INK, zorder=3))
        ax.text(x, .99, 'Far' if sign == -1 else 'Facing', ha='center', va='center', color=INK,
                bbox=dict(fc='white', ec='none', pad=2), fontsize=10, weight='bold')


def plot(folder: Path, destination: Path):
    data = example(folder)
    fig = plt.figure(figsize=(14.2, 8.5), facecolor='white')

    def text(x, y, label, size=11, color=INK, bold=False, ha='left'):
        fig.text(x, y, label, color=color, fontsize=size, ha=ha, va='center',
                 weight='bold' if bold else 'normal')

    def line(x, y, u, v):
        fig.add_artist(Line2D([x, u], [y, v], color=PALE, transform=fig.transFigure, lw=1.))

    text(.044, .938, 'A 1 µm shift can put the 1% target in doubt', 23, INK, True)
    text(.044, .883, 'Two vortex rings at release   /   9 mm gap   /   Estimated slowing of spreading', 12, MUTED)
    line(.044, .839, .958, .839)
    line(.348, .116, .348, .803)
    text(.044, .786, 'Move both outlines down', 13, GOLD, True)
    text(.044, .745, 'The grid and velocity arrows stay put.', 10.5, MUTED)
    schematic(fig.add_axes([.045, .492, .267, .245]), False)
    text(.044, .446, 'Move everything down', 13, TEAL, True)
    text(.044, .405, 'The same arrows meet the same outlines.', 10.5, MUTED)
    schematic(fig.add_axes([.045, .151, .267, .245]), True)
    text(.044, .116, 'Dashed outlines show the original positions.', 9.5, MUTED)
    text(.044, .086, 'The shift is exaggerated in both sketches.', 9.5, MUTED)

    text(.384, .786, 'How far did the estimate move?', 15, INK, True)
    text(.384, .737, 'Lower grid placement with point readings. Both outlines move 1 µm on a fixed grid.', 11, MUTED)
    ax = fig.add_axes([.459, .276, .385, .404])
    ax.set(xlim=(-1.018, -.936), ylim=(-.5, 4.5))
    ax.spines[:].set_visible(False)
    ax.set_yticks(range(4, -1, -1), [r[0] for r in data])
    ticks = [-1., -.98, -.96, -.94]
    ax.set_xticks(ticks, [f'−{abs(t):.2f}%' for t in ticks])
    ax.tick_params(axis='both', length=0, pad=10, colors=MUTED, labelsize=11)
    ax.axvspan(-1.018, -1., color='#fff4e5')
    ax.axvline(-1., lw=1.6, ls=(0, (4, 2)), color=GOLD)
    for x in ticks[1:]:
        ax.axvline(x, lw=.8, color=PALE)
    for y, (label, p, lo, hi, decision) in zip(range(4, -1, -1), data, strict=True):
        color = GOLD if decision == 'unresolved' else TEAL if label != 'No shift' else INK
        ax.plot([lo, hi], [y, y], lw=2.2, color=color, marker='|', markersize=10, mew=1.6)
        ax.scatter(p, y, color=color, s=75, edgecolors='white', lw=1.2, zorder=4)
        ax.text(max(p, -.991), y+.21, f'−{abs(p):.5f}%', color=color, ha='center', fontsize=10.8,
                bbox=dict(fc='white', ec='none', pad=.45),
                weight='bold')
        ax.text(1.04, y, 'Unresolved' if decision == 'unresolved' else 'Pass',
                transform=ax.get_yaxis_transform(), va='center', color=color, weight='bold', fontsize=11)
    text(.384, .186, 'Signed error as a percentage of the partner’s initial slowing', 12, INK, True)
    text(.384, .136, 'Each bar extends four times the numerical uncertainty on each side of the dot.', 10.6, MUTED)
    baseline, = [p for label, p, *_ in data if label == 'No shift']
    text(.384, .097, f'Two bars cross −1%. Moving the whole measurement keeps the error at '
         f'−{abs(baseline):.5f}%.', 10.6, MUTED)
    fig.savefig(destination, dpi=150, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
