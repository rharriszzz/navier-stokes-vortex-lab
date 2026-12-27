"""Movement conflicts and the extra ten at 0.8 µm between marks."""
import argparse
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from .plot_ring_flight import LINE
from .plot_ring_map import INK, MUTED, RED, TEAL
from .plot_ring_remainder import read


def plot(folder: Path, destination: Path):
    phases = {r['phase']: r for r in read(folder, 'phases')
              if r['delta'] == '4/5' and r['mode'] == 'fixed'}
    rows = [(phases[r['phase']], int(r['hidden'])) for r in read(folder, 'results')
            if r['phase'] in phases and r['kept'] == r['reference'] == 'none']
    example, = [r for r in read(folder, 'examples') if r['geometry'] == '2205'
                and r['mode'] == 'fixed' and r['sample'] == '-1/1000']
    if len(rows) != 9 or example['steps'] != '0 2 0 -2' or example['z'] != 'AABC':
        raise ValueError('unexpected phase or movement selection')
    fig = plt.figure(figsize=(14, 8))

    def text(x, y, s, size=12, color=INK, bold=False, ha='left'):
        fig.text(x, y, s, ha=ha, va='center', size=size, color=color,
                 weight='bold' if bold else 'normal')

    def line(x1, y1, x2, y2):
        fig.add_artist(Line2D([x1, x2], [y1, y2], transform=fig.transFigure, color=LINE, lw=1))

    text(.045, .93, 'A small change in alignment adds ten ambiguous comparisons', 21, bold=True)
    text(.045, .862, 'Marks are 0.8 µm apart on both sides. Only the four signed movements are saved. '
         'The relative phase is known and fixed.', 12.1, MUTED)
    text(.045, .77, 'How many comparisons are ambiguous?', 13.5, bold=True)
    ax = fig.add_axes([.083, .36, .388, .335])
    ax.set(xlim=(-.43, .43), ylim=(47, 70))
    ax.spines[:].set_visible(False)
    ax.set_xticks([-.4, -.2, 0, .2, .4], ['−0.4', '−0.2', '0', '0.2', '0.4'])
    ax.set_yticks([50, 56, 66])
    ax.tick_params(length=0, pad=7, colors=MUTED, labelsize=11.5)
    ax.grid(axis='y', color=LINE, lw=1)
    ax.set_xlabel('Far phase minus facing phase (µm)', labelpad=12, color=INK, fontsize=12)
    singletons, intervals = {}, []
    for r, n in rows:
        a, b = float(F(r['lower'])), float(F(r['upper']))
        if a == b:
            singletons[a] = n
        else:
            intervals.append((a, b, n))
    for a, b, n in intervals:
        color = RED if n == 66 else TEAL
        ax.plot([a, b], [n, n], lw=3.4, color=color, zorder=3)
        for x in (a, b):
            if singletons[x] != n:
                ax.plot(x, n, 'o', ms=9, mew=2, mec=color, mfc='white', zorder=4)
    for x, n in singletons.items():
        if n != 56 or x in (-.4, 0, .4):
            ax.plot(x, n, 'o', ms=8, color=INK, zorder=5)
    ax.text(-.20, 68.1, '66 except at the open circles', ha='center', color=RED, size=11)
    ax.text(.20, 58, '56 throughout', ha='center', color=TEAL, size=11.4)
    ax.text(-.16, 50, '50 at exactly −0.2', color=INK, va='center', size=11.3,
            bbox=dict(facecolor='white', edgecolor='none', pad=2.5))
    line(.504, .234, .504, .797)
    text(.535, .77, 'The extra match on each map at −0.001 µm', 13.5, bold=True)
    text(.535, .707, 'Each side moves two saved steps in both records.', 11.7, MUTED)
    for i, (a, title, color) in enumerate((('a', 'Incompatible estimates', RED),
                                           ('b', 'Two accurate estimates', TEAL))):
        y = .618 - .214*i
        text(.535, y, title, 12.6, color, True)
        start = tuple(map(int, example['start_'+a].split()))
        delta = tuple(map(int, example['steps'].split()[1::2]))
        for j, (v, q) in enumerate(zip(start, delta, strict=True)):
            yy = y - .064 - .062*j
            text(.535, yy, ('Facing', 'Far')[j], 11.4, MUTED)
            first = ('Down', 'Up')[j] if i == 0 else 'Center'
            last = ('Up', 'Down')[j]
            text(.604, yy, f'{first} → {last}', 11.7)
            text(.742, yy, f'{2-i} µm', 11.8, INK, True)
            text(.842, yy, f'{v} → {v+q} steps'.replace('-', '−'), 11.5)
        if not i:
            line(.535, y-.169, .955, y-.169)

    line(.045, .195, .955, .195)
    text(.045, .135, 'The starting height difference separates the two records. It is −2 steps in the first and zero in the second.',
         12, INK, True)
    text(.045, .078, 'Filled dots give the count at a boundary. A shift of either half step gives the same alignment. '
         'No circulation comparison is used here.', 11.25, MUTED)
    fig.savefig(destination, dpi=128, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
