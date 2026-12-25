"""Compare the all-width error bounds with direct measurements on the same scale."""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from .plot_ring_map import INK, MUTED, TEAL, GOLD, RED, LABELS


def plot(folder: Path, destination: Path):
    with (folder/'summary.csv').open(newline='') as f:
        rows = list(csv.DictReader(f))
    order = ['nominal']+[f'{v}_{d}' for v in ('gamma', 'core', 'gap', 'tilt') for d in ('low', 'high')]
    if [r['release'] for r in rows] != order or any(r['direct_count'] != r['passes'] for r in rows):
        raise ValueError('release order or direct results changed')
    count = sum(r['enclosure'] == 'sufficient' for r in rows)
    total = sum(int(r['passes']) for r in rows)
    fig = plt.figure(figsize=(12.7, 7.6))

    def label(x, y, text, size=11, color=INK, bold=False, ha='left'):
        fig.text(x, y, text, ha=ha, va='center', color=color, fontsize=size,
                 weight='bold' if bold else 'normal')

    label(.042, .936, f'The bounds confirm less than 1% error for {count} of 9 releases',
          19.5, bold=True)
    label(.042, .871, 'All '+str(total)+' direct checks pass. The wider limits cover every grid '
          'shift and every true width from a point to 0.5 mm.', 11.7, MUTED)
    for x, color, text in [(.043, TEAL, 'Bound inside 1%'), (.286, GOLD, 'Inconclusive bound'),
                           (.553, INK, 'Direct checks'), (.78, RED, '1% limits')]:
        line = Line2D([x, x+.038], [.798]*2, transform=fig.transFigure, color=color,
                      lw=1.4 if color == RED else (7 if color == INK else 3.4),
                      marker='|' if color in (TEAL, GOLD) else '', markersize=10,
                      markeredgewidth=1.5, ls='--' if color == RED else '-', solid_capstyle='butt')
        fig.add_artist(line)
        label(x+.051, .798, text, 10.8)
    label(.042, .721, 'Modeled release', bold=True)
    label(.502, .721, 'Signed error in estimated slowing', bold=True, ha='center')
    label(.824, .721, 'All widths', bold=True, ha='center')
    label(.936, .721, 'Checks', bold=True, ha='center')

    y0, height = .199, .49
    ax = fig.add_axes([.222, y0, .554, height])
    ax.set(xlim=(-1.32, 1.32), ylim=(-.5, 8.5), yticks=[], xticks=[-1., -.5, 0., .5, 1.],
           xticklabels=['−1%', '−0.5%', '0', '+0.5%', '+1%'])
    ax.axvspan(-1., 1., color='#eef5f5')
    for x in (-1., 1.):
        ax.axvline(x, color=RED, lw=1.25, ls='--')
    for x in (-.5, 0., .5):
        ax.axvline(x, color='#a5babe' if x == 0 else '#d5e3e5', lw=1.)
    for y in (1.5, 3.5, 5.5, 7.5):
        ax.axhline(y, color='white', lw=2.6)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=6, labelcolor=MUTED, labelsize=10.5)
    for i, (r, name) in enumerate(zip(rows, ('Nominal', *LABELS), strict=True)):
        y = 8-i
        mark = y0+(y+.5)*height/9
        passed = r['enclosure'] == 'sufficient'
        color = TEAL if passed else GOLD
        label(.042, mark, name, 11.3)
        label(.824, mark, 'Pass' if passed else 'Open', 11.2, color, True, 'center')
        label(.936, mark, r['passes']+'/'+r['direct_count'], 11.1, INK, False, 'center')
        lo, hi = float(r['low_all']), float(r['high_all'])
        a, b = float(r['direct_low']), float(r['direct_high'])
        if not lo <= a <= b <= hi:
            raise ValueError('direct checks outside bounds')
        ax.plot([lo, hi], [y, y], color=color, marker='|', markersize=13, markeredgewidth=1.5,
                lw=3.4, solid_capstyle='butt')
        ax.plot([a, b], [y, y], color=INK, lw=7, solid_capstyle='butt')
    label(.042, .098, 'Negative errors underestimate the slowing. Positive errors overestimate it. '
          'Both ranges include numerical sensitivity.', 10.8, MUTED)
    label(.042, .048, 'Each release uses exact model readings on an aligned 0.5 mm grid, known '
          'outlines and the same 0.5 mm correction.', 10.8, MUTED)
    fig.savefig(destination, dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
