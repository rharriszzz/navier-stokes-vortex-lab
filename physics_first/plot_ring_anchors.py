"""Two ways to save the same two-step change on a 0.8 µm grid."""
import argparse
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from .plot_ring_flight import LINE
from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_order import RUST
from .plot_ring_remainder import read


def number(x):
    return f'{float(x):g}'.replace('-', '−')


def axis_example(ax, r, row, start, color):
    d, z = F(r['delta']), F(r['phase'])
    marks = [z+d*((s-z+d/2)//d) for s in (-1, 0, 1)]
    a, b = ((marks[i+1]-marks[i])/d for i in (0,1))
    if (int(r['a']), int(r['b'])) != (a,b) or (marks[2]-marks[start])/d != 2:
        raise ValueError('two-step illustration')
    if row['value'] != str(int(a==b)) or int(row['alert_steps' if start==0 else 'accurate_steps']) != 2:
        raise ValueError('reference did not match')
    ax.set(xlim=(-1.85, 1.85), ylim=(-.55, 2.55))
    ax.set_axis_off()
    ax.plot([-1.65, 1.65], [1, 1], color=LINE, lw=2)
    for n in range(-3, 4):
        x = float(z+n*d)
        if abs(x) <= 1.65:
            ax.plot([x, x], [.895, 1.105], color=MUTED, lw=1.3)
    for idx, (s, m) in enumerate(zip((-1, 0, 1), marks, strict=True)):
        h = float(m)
        c = color if idx in (start, 2) else MUTED
        ax.annotate('', (h, 1.05), (s, 1.92), arrowprops=dict(arrowstyle='-|>', color=MUTED,
                    lw=1.3, mutation_scale=12, linestyle=(0, (3, 3))))
        ax.plot(s, 1.94, 'o', mec=c, mfc='white', mew=2, ms=10)
        ax.text(s, 2.25, number(s), ha='center', va='center', color=c, size=12)
        ax.plot(h, 1, 'o', mec='white', mfc=c, mew=1.7, ms=11, zorder=3)
        ax.text(h, .65, number(m), ha='center', va='center', color=c, size=12, weight='bold')
    for first, last, count in [(marks[0], marks[1], a), (marks[1], marks[2], b)]:
        left, right = float(first), float(last)
        ax.plot([left, left, right, right], [.385, .24, .24, .385], color=MUTED, lw=1.4)
        ax.text((left+right)/2, -.045, '1 step' if count == 1 else '2 steps', ha='center',
                va='center', size=11.7, color=MUTED)
    ax.annotate('', (float(marks[2]), 1), (float(marks[start]), 1),
                arrowprops=dict(arrowstyle='-|>', color=color, lw=3, mutation_scale=20, shrinkA=6, shrinkB=6))
    ax.annotate('', (1, 1.94), ((-1, 0)[start], 1.94),
                arrowprops=dict(arrowstyle='-|>', color=color, lw=3, mutation_scale=20, shrinkA=6, shrinkB=6))


def plot(folder: Path, destination: Path):
    phases = {r['cell']: r for r in read(folder, 'phases')}
    rows = {(r['cell'], r['reference']): r for r in read(folder, 'narrow')}
    fig = plt.figure(figsize=(14.8, 8.45))

    def text(x, y, s, size=12, color=INK, bold=False, ha='center'):
        fig.text(x, y, s, size=size, ha=ha, va='center', color=color,
                 weight='bold' if bold else 'normal')

    def rule(x, y, u, v):
        fig.add_artist(Line2D([x, u], [y, v], color=LINE, transform=fig.transFigure, lw=1))

    text(.04, .94, 'Two saved steps can mean two different distances', 21, bold=True, ha='left')
    text(.04, .875, 'Narrow map   ·   The vertical coordinate increases to the right. '
         'True levels and saved marks are in µm. Both grids have 0.8 µm between marks.', 12, MUTED, ha='left')
    rule(.04, .83, .96, .83)
    rule(.5, .375, .5, .796)
    for x, key, start, color, title, answer in [
            (.27, 'A', 0, RUST, '15 → 23    ·    A true move of 2 µm', 'Equal gaps   ·   Two steps span both'),
            (.73, 'B', 1, TEAL, '0 → 23    ·    A true move of 1 µm', 'Unequal gaps   ·   Two steps span just one')]:
        text(x, .766, title, 15, color, True)
        text(x, .712, f"Grid offset {number(F(phases[key]['phase']))} µm", 11.9, MUTED)
        axis_example(fig.add_axes([x-.214, .416, .428, .262]), phases[key], rows[key, 'equal'], start, color)
        text(x, .397, answer, 12.4, INK, True)
    rule(.04, .348, .96, .348)
    text(.04, .292, 'Compare both pairs on one grid', 13.8, bold=True, ha='left')
    text(.04, .226, 'Without the reference, retain “uncertain”', 11.8, MUTED, ha='left')
    text(.04, .179, 'for two steps. The two records still differ.', 11.8, MUTED, ha='left')
    for x, label in [(.526, 'Offset (µm)'), (.709, '15 → 23'), (.883, '0 → 23')]:
        text(x, .293, label, 12.3, bold=True)
    for y, key in [(.229, 'A'), (.166, 'B')]:
        r = rows[key, 'none']
        text(.526, y, number(F(r['phase'])), 11.7)
        for x, group in [(.709, 'alert'), (.883, 'accurate')]:
            n = int(r[group+'_steps'])
            text(x, y, f"{n} {'step' if n == 1 else 'steps'}   ·   {r[group+'_answer']}", 11.7)
    rule(.04, .108, .96, .108)
    text(.04, .054, 'Arrows show the facing side. The table uses the larger vertical change across both sides '
         'and asks whether it covered 2 µm.', 11.6, MUTED, ha='left')
    fig.savefig(destination, dpi=128, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
