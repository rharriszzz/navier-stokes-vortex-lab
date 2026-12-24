"""Signed grid errors at all 36 combinations of spacing, placement and gap."""
import argparse
import csv
from collections import Counter
from itertools import product
from pathlib import Path

import matplotlib.pyplot as plt

from .plot_ring_map import INK, MUTED, TEAL, RED, GOLD

STYLES = {'pass': (TEAL, 'o'), 'fail': (RED, 'D'), 'unresolved': (GOLD, '^')}


def plot(folder: Path, destination: Path):
    with (folder/'comparison.csv').open() as stream:
        rows = {(r['release'], float(r['h_mm']), float(r['phase_x']), float(r['phase_z'])): r
                for r in csv.DictReader(stream)}
    if Counter(r['decision'] for r in rows.values()) != {'pass': 32, 'fail': 3, 'unresolved': 1}:
        raise ValueError('unexpected grid results')
    fig = plt.figure(figsize=(12.6, 8.3))
    def label(x, y, text, size=11, color=INK, bold=False, ha='left'):
        fig.text(x, y, text, fontsize=size, color=color, weight='bold' if bold else 'normal',
                 va='center', ha=ha)
    label(.035, .944, 'Only the finest grid passed at all twelve tested placements and gaps', 18.2,
          bold=True)
    label(.035, .888, 'Signed error as a share of the initial slowing. Positive values mean too much '
          'slowing. The dashed line shows the ideal map.', 11.2, MUTED)
    bottom, height = .243, .535
    label(.037, .82, 'Spacing', 11, bold=True)
    label(.13, .82, 'Offset (x, z)', 11, bold=True)
    settings = list(product((.5, .25, .125), (0., .5), (0., .5)))
    for i, (h, x, z) in enumerate(settings):
        if not i % 4:
            label(.037, bottom+height*(10-i)/12, f'{h:g} mm', 11.2, bold=True)
            if i:
                y = bottom+height*(12-i)/12
                fig.add_artist(plt.Line2D([.037, .967], [y, y], color='#b5cdd5', lw=1.15))
        phase = ['½' if p else '0' for p in (x, z)]
        label(.168, bottom+height*(11.5-i)/12, '  ,  '.join(phase), 11.1, MUTED, ha='center')
    for j, (key, left, ticks) in enumerate((
            ('gap_low', .7, [.8, 1., 1.2]), ('nominal', -.2, [-.1, .1, .3]),
            ('gap_high', -1.1, [-1., -.8, -.6]))):
        start, width = .225+j*.252, .164
        label(start+.108, .82, f'{7+j} mm gap', 12.8, INK, True, 'center')
        ax = fig.add_axes([start, bottom, width, height])
        ax.set(ylim=(-.5, 11.5), xlim=(left, left+.7), yticks=[])
        ax.spines[:].set_visible(False)
        ax.axvspan(-1, 1, color='#e7f4f1')
        for x in (-1, 1):
            ax.axvline(x, color=RED, lw=1.2)
        exact = float(rows[key, *settings[0]]['base_pct'])
        ax.axvline(exact, color='#607c8c', ls='--', lw=1)
        ax.set_xticks(ticks, [f'{x:+.1f}%'.replace('-', '−') for x in ticks])
        ax.tick_params(axis='x', length=0, labelsize=10.5, labelcolor=MUTED, pad=6)
        for i, spec in enumerate(settings):
            row = rows[key, *spec]
            x, y = float(row['pct']), 11-i
            color, marker = STYLES[row['decision']]
            ax.plot([exact, x], [y, y], lw=1.6, color=color, alpha=.6)
            ax.scatter(x, y, marker=marker, color=color, edgecolor='white', s=60, zorder=3)
            value = f'{x:+.3f}%'.replace('-', '−') if row['sign_pct'] != 'unresolved' else '≈ 0%'
            ax.text(left+.74, y, value, va='center', ha='left',
                    color=color, weight='bold' if row['decision'] != 'pass' else 'normal', fontsize=10.3)
    for i, (key, (color, marker)) in enumerate(STYLES.items()):
        x = .046+.147*i
        fig.add_artist(plt.Line2D([x], [.148], marker=marker, color=color, ms=7))
        label(x+.015, .148, key.capitalize(), 11.3, color, True)
    label(.51, .148, 'Shading marks the 1% target. Each panel spans 0.7 points.', 10.6, MUTED)
    label(.037, .089, 'Offsets are fractions of the grid spacing. The same grid covers both sides of '
          'the ring. Each outline encloses half the circulation.', 10.8)
    label(.037, .044, '≈ 0% indicates an uncertain direction. The 9 mm triangle falls inside the target '
          'but its margin fails the uncertainty test.', 10.8, MUTED)
    fig.savefig(destination, dpi=145)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
