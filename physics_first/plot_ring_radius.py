"""Draw R338 from its two saved tables without evaluating any vortex fields."""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter


def plot(folder, destination):
    with (folder/'budgets.csv').open() as f:
        half = {(float(r['gap_mm']), int(r['paired'])): r for r in csv.DictReader(f)
                if r['fraction'] == '0.5' and r['level'] == 'fine' and r['center'] == 'line'}
    with (folder/'comparison.csv').open() as f:
        results = {(float(r['gap_mm']), float(r['fraction'])): r for r in csv.DictReader(f)
                   if r['quantity'] == 'speed_mm_s' and r['case'] == 'pair'}
    ink, muted, grid = '#182e42', '#475f70', '#dfE5e7'
    inward, outward = '#00776e', '#aa470d'
    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 4.65))
    fig.subplots_adjust(left=.083, right=.97, top=.68, bottom=.24, wspace=.38)
    fig.text(.035, .90, 'Does the core start to tighten?', fontsize=19, weight='bold', color=ink)
    fig.text(.035, .822, 'Radius change at release in mm/s     •     Negative means narrowing. Positive means spreading.',
             fontsize=11, color=muted)
    for ax in left, right:
        ax.set_axisbelow(True)
        ax.grid(axis='x', color=grid, linewidth=.8)
        ax.axvline(0, color=ink, linewidth=1, zorder=1)
        ax.tick_params(length=0, colors=muted, labelsize=10, pad=8)
        ax.spines[:].set_visible(False)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f'{x:g}'.replace('-', '−')))
    left.set_title('What moves the half-circulation radius?', **title_style(ink))
    for y, key in enumerate([(9, 1), (8, 1), (8, 0)]):
        r = half[key]
        for part, color in [('transport', inward), ('diffusion', outward)]:
            v = -1000 * float(r[part])/float(r['slope'])
            if abs(v) < 1e-9:
                continue
            left.barh(y, v, height=.41, color=color)
            left.text(v/2, y, f'{v:+.3f}'.replace('-', '−'), color='white', ha='center',
                      va='center', weight='bold', fontsize=10)
    left.set(yticks=[0, 1, 2], yticklabels=['9 mm', '8 mm', 'Alone'],
             xlim=(-1.05, 1.05), ylim=(-.52, 2.55), xticks=[-1, -.5, 0, .5, 1])
    left.text(.23, -.30, '←  Flow relative to rim', color=inward, ha='center', transform=left.transAxes)
    left.text(.76, -.30, 'Viscous spreading  →', color=outward, ha='center', transform=left.transAxes)
    right.set_title('Net rate for each circle in the pair', **title_style(ink))
    for y, f in enumerate((.75, .5, .25)):
        for gap, color in [(8, inward), (9, outward)]:
            row = results[gap, f]
            rate = float(row['line'])
            right.errorbar(rate, y, xerr=float(row['combined']), marker='o' if gap == 8 else 's',
                           ms=7, capsize=5, color=color, lw=1.8)
            right.text(rate, y+.19, f'{rate:+.3f}'.replace('-', '−'), ha='center',
                       fontsize=10, weight='bold', color=color)
    right.set(yticks=[0, 1, 2], yticklabels=['75%', '50%', '25%'], xlim=(-.23, .135),
              ylim=(-.52, 2.65), xticks=[-.2, -.15, -.1, -.05, 0, .05, .1])
    right.text(.30, -.30, '●  8 mm gap', color=inward, ha='center', transform=right.transAxes)
    right.text(.78, -.30, '■  9 mm gap', color=outward, ha='center', transform=right.transAxes)
    fig.text(.035, .035, 'Circles enclose fixed fractions of the original circulation. Bars on points include the change of center.',
             fontsize=9.5, color=muted)
    fig.savefig(destination, dpi=150)
    plt.close(fig)


def title_style(color):
    return dict(color=color, loc='left', fontsize=12, fontweight='bold', pad=11)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
