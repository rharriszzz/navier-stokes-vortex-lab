"""R393. Plot the sizes of both terms and compare full intervals on a single pair."""
import argparse
import csv
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from .plot_ring_flight import BLUE, LINE
from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_parity import interval

UNIT = 10**6


def read(folder, name):
    with (folder/(name+'.csv')).open() as stream:
        return list(csv.DictReader(stream))


def axes(ax, limits, ticks):
    ax.set_xticks(ticks)
    ax.tick_params(axis='x', length=0, colors=MUTED, labelsize=10.8, pad=8)
    ax.spines[:].set_visible(False)
    ax.set_yticks([])
    ax.set_xlim(*limits)
    for t in ticks:
        if t:
            ax.axvline(t, color=LINE, lw=.9, zorder=0)
        else:
            ax.axvline(0, color=INK, lw=1.1, zorder=0, ls=(0, (3, 3)))


def terms(ax, folder):
    rows = [r for r in read(folder, 'sections') if r['first'] == '0']
    axes(ax, (-.06, 2.06), [0, .5, 1., 1.5, 2.])
    ax.set_ylim(-.6, 3.6)
    for y, (side, pair, label) in enumerate([('far', '34', 'Vertical'), ('far', '12', 'Horizontal'),
                                           ('facing', '34', 'Vertical'), ('facing', '12', 'Horizontal')]):
        group = [r for r in rows if r['side'] == side and r['second'] in pair]
        if len(group) != 20:
            raise ValueError('all single moves')
        if y in (1, 3):
            ax.text(-.79, y+.20, side.title()+' side', va='center', color=INK, size=11.8, weight='bold')
        ax.text(-.79, y-.17, label, va='center', color=MUTED, size=11.1)
        for name, color in [('smooth', TEAL), ('jump', BLUE)]:
            values = [(UNIT*abs(F(r[name])), 4*UNIT*F(r[name+'_cost'])) for r in group]
            lo = max(0., min(float(v-e) for v, e in values))
            hi = max(float(v+e) for v, e in values)
            a = min(float(v) for v, e in values)
            b = max(float(v) for v, e in values)
            ax.plot([lo, hi], [y, y], lw=1.45, color=color)
            ax.plot([lo, hi], [y, y], '|', ms=11, mew=1.5, color=color)
            ax.add_patch(Rectangle((a, y-.072), b-a, .144, color=color, zorder=3))
    ax.axhline(1.5, color=LINE, lw=1.)


def example(ax, folder):
    r, = [r for r in read(folder, 'comparisons') if r['case'] == 'narrow' and
          r['width_mm'] == '0.0' and r['first'] == '6' and r['second'] == '18']
    axes(ax, (-895, 528), [-800, -600, -400, -200, 0, 200, 400])
    ax.set_ylim(-.42, 3.64)
    ax.text(0, 3.91, 'Zero', color=INK, fontsize=11.2, ha='center')
    v = UNIT*float(F(r['observed']))
    for y, label, color, marker, error, message in [
        (2.52, 'From both endpoints', BLUE, 's', 'direct', 'Sign unresolved'),
        (.42, 'Slope plus remainder', TEAL, 'o', 'combined_cost', 'Clearly negative')]:
        e = 4*UNIT*float(F(r[error]))
        interval(ax, v, v-e, v+e, y, color, marker)
        def text(x, y0, phrase, col, bold):
            ax.text(x, y0, phrase, fontsize=11.8, va='center', color=col,
                    weight='bold' if bold else 'normal',
                    bbox=dict(facecolor='white', edgecolor='none', pad=1.5))
        text(-856, y+.58, label, color, True)
        text(-856, y-.52, message, INK, False)
        text(59, y+.58, f'{v:.1f} ± {e:.1f}'.replace('-', '−'), color, True)
    ax.axhline(1.43, color=LINE, lw=1.)


def plot(folder: Path, destination: Path):
    fig = plt.figure(figsize=(16., 8.64))
    def label(x, y, s, size=12., c=INK, bold=False):
        fig.text(x, y, s, color=c, va='center', fontsize=size, weight='bold' if bold else 'normal')
    def line(x, y, u, v):
        fig.add_artist(Line2D([x, u], [y, v], lw=1., color=LINE, transform=fig.transFigure))

    label(.04, .937, 'Accounting for the full move resolves 40 uncertain signs', 21.4, bold=True)
    label(.04, .874, 'Both methods give the same change in flow. The second calculation isolates '
          'the small departure from the local slope.', 13., MUTED)
    line(.04, .818, .96, .818)
    line(.51, .151, .51, .78)
    label(.04, .755, 'Size of each contribution  ·  µm²/s', 15.4, bold=True)
    label(.04, .693, 'Within cells', 12., TEAL, True)
    label(.156, .693, 'At grid lines', 12., BLUE, True)
    label(.278, .693, '20 single moves per row', 11.6, MUTED)
    terms(fig.add_axes([.154, .274, .331, .353]), folder)
    label(.04, .183, 'Within-cell curvature is larger in all 80 single moves.', 11.45, bold=True)
    label(.543, .755, 'Signed flow change  ·  µm²/s', 15.4, bold=True)
    label(.543, .693, 'Narrow, point readings, both traces move right and down.', 11.6, MUTED)
    example(fig.add_axes([.553, .274, .395, .331]), folder)
    label(.543, .183, 'The new interval includes the full remainder.', 11.45, bold=True)
    line(.04, .133, .96, .133)
    label(.04, .089, 'Thick bars on the left span central magnitudes. Thin bars include four '
          'times the numerical allowance, limited to nonnegative sizes on the left.', 11.1, MUTED)
    label(.04, .047, 'On the right, both outlines go from 1 µm left of the originals to 1 µm below '
          'them. The two calculations use the same recorded velocities.', 11.1, MUTED)
    fig.savefig(destination, dpi=132, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
