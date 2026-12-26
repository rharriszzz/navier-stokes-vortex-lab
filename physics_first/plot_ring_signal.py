"""R394. Compare the usefulness of circulation and two actual single moves."""
import argparse
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from .plot_ring_flight import BLUE, LINE
from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_parity import interval
from .plot_ring_remainder import axes, read


def coverage(ax, folder):
    pairs = read(folder, 'comparisons')
    singles = read(folder, 'assignments')
    rows = [('Incompatible', [r for r in pairs if r['band'] == 'incompatible'], 'direct_resolved'),
            ('Both accurate', [r for r in pairs if r['outcomes'] == 'pass_pass'], 'direct_resolved'),
            ('Miss', [r for r in singles if r['decision'] == 'fail'], 'previous'),
            ('Accurate', [r for r in singles if r['decision'] == 'pass' and int(r['index'])], 'previous')]
    ax.set(xlim=(0, 1), ylim=(-.04, 4.08))
    ax.set_axis_off()
    for y, title in [(3.88, 'Two different tracings'), (1.78, 'Compared with the original')]:
        ax.text(0, y, title, va='center', color=INK, size=12, weight='bold')
    for y, (title, group, previous) in zip([3.19, 2.45, 1.09, .35], rows, strict=True):
        ax.text(0, y, title, va='center', size=11.3, color=MUTED)
        for column, color, dy in [(previous, BLUE, .15), ('resolved', TEAL, -.15)]:
            n = sum(int(r[column]) > 0 for r in group)
            length = .49*n/len(group)
            ax.plot([.27, .76], [y+dy]*2, color='#ECF1F5', lw=9, solid_capstyle='butt')
            ax.plot([.27, .27+length], [y+dy]*2, color=color, lw=9, solid_capstyle='butt')
            ax.text(.995, y+dy, f'{n:,} / {len(group):,}', ha='right', va='center',
                    color=color, weight='bold', size=11.2)


def moves(ax, folder):
    rows = read(folder, 'sections')
    axes(ax, (-400, 400), [-400, -200, 0, 200, 400])
    ax.set_ylim(-.05, 4.)
    for y, name in [(2.64, 'lower'), (.56, 'narrow')]:
        r, = [r for r in rows if r['case'] == name and r['width_mm'] == '0.0'
              and r['side'] == 'facing' and (r['first'], r['second']) == ('0', '3')]
        ax.text(-400, y+1.05, name.title()+' placement', color=INK, size=12, weight='bold',
                bbox=dict(facecolor='white', edgecolor='none', pad=1.5))
        for label, value, cost, offset, marker, color in [
                ('Slope', 'local', 'local_cost', .42, 's', BLUE),
                ('Full change', 'observed', 'cost', -.24, 'o', TEAL)]:
            x, e = 1e6*float(F(r[value])), 4e6*float(F(r[cost]))
            interval(ax, x, x-e, x+e, y+offset, color, marker)
            left = x > -110
            ax.text(-395 if left else 395, y+offset,
                    f'{label}   {x:+.1f} ± {e:.1f}'.replace('-', '−'),
                    size=11.3, ha='left' if left else 'right', va='center', color=color,
                    bbox=dict(facecolor='white', edgecolor='none', pad=1.5))
    ax.axhline(1.95, color=LINE, lw=1.)


def plot(folder, destination):
    fig = plt.figure(figsize=(16., 8.64))
    def label(x, y, s, size=12., c=INK, bold=False):
        fig.text(x, y, s, color=c, va='center', fontsize=size, weight='bold' if bold else 'normal')
    def line(x, y, u, v):
        fig.add_artist(Line2D([x, u], [y, v], lw=1., color=LINE, transform=fig.transFigure))
    label(.04, .937, 'Circulation changes even when both tracings give accurate estimates', 20.7, bold=True)
    label(.04, .875, 'The full calculation detects a difference in all 146 incompatible pairs '
          'and in 994 pairs where both estimates are within 1% of the modeled slowing.', 12.7, MUTED)
    line(.04, .818, .96, .818)
    line(.509, .147, .509, .78)
    label(.04, .757, 'Clear change on at least one outline', 15., bold=True)
    label(.04, .697, 'Earlier calculation', 11.7, BLUE, True)
    label(.219, .697, 'Full calculation', 11.7, TEAL, True)
    coverage(fig.add_axes([.04, .217, .439, .433]), folder)
    label(.04, .174, 'Bars show the share in each group. Groups stay fixed.', 11.25, bold=True)
    label(.54, .757, 'Facing circulation change  ·  µm²/s', 15., bold=True)
    label(.54, .697, 'Move the facing outline down 1 µm on two point maps.', 11.75, MUTED)
    moves(fig.add_axes([.552, .275, .39, .366]), folder)
    label(.54, .174, 'Both estimates miss. Only the first change clears zero.', 11.3, bold=True)
    line(.04, .131, .96, .131)
    label(.04, .088, 'Incompatible pairs cannot both meet 1% for any common slowing. '
          'The lower two groups compare a displaced tracing with the original on its own map.', 11.1, MUTED)
    label(.04, .046, 'Whiskers show four times the numerical allowance. '
          'The full change includes curvature inside each cell and changes of slope at grid lines.', 11.1, MUTED)
    fig.savefig(destination, dpi=132, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
