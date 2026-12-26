"""Two comparisons of circulation ranges on the same Narrow point map."""
import argparse
import csv
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from .plot_ring_flight import LINE
from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_order import RUST

ARCHIVE = Path(__file__).resolve().parents[1]/'docs/physics-first/r395'


def load(folder):
    with (folder/'contacts.csv').open() as stream:
        available = {(int(r['alert']), int(r['accurate'])): r for r in csv.DictReader(stream)
                     if r['problem'] == 'pairs'}
    left = available[1489, 1485]
    right = available[1392, 1428]
    if left['signed'] != '0' or left['absolute_center'] != '1' or right['chosen'] != 'both':
        raise ValueError('changed examples')
    with (ARCHIVE/'readings.csv').open() as stream:
        raw = {int(r['id']): r for r in csv.DictReader(stream) if r['problem'] == 'pairs'}
    def box(i, orientation=1):
        r = raw[i]
        if (r['case'], r['width_mm']) != ('narrow', '0.0'):
            raise ValueError('wrong map')
        return [(orientation*10**6*float(F(r[s])), 4*10**6*float(F(r[s+'_cost']))) for s in ('facing', 'far')]
    return (box(1489), box(1485)), (box(1392), box(1428, -1))


def panel(ax, boxes, xlim, ylim, xticks, yticks, sample=None):
    ax.spines[:].set_visible(False)
    ax.tick_params(axis='both', colors=MUTED, labelsize=10, length=0, pad=7)
    ax.set(xlim=xlim, ylim=ylim, xticks=xticks, yticks=yticks)
    ax.set_xlabel('Facing change  ·  µm²/s', color=MUTED, fontsize=11, labelpad=8)
    ax.set_ylabel('Far change  ·  µm²/s', color=MUTED, fontsize=11, labelpad=9)
    ax.grid(color=LINE, lw=.8)
    ax.set_axisbelow(True)
    ax.axhline(0, color=MUTED, lw=1.1, ls=(0,(3,3)))
    for ((x, dx), (y, dy)), color, marker, style in zip(boxes, (RUST, TEAL), ('s', 'o'),
                                                        ('-', '--'), strict=True):
        if sample and (abs(x-sample[0]) >= dx or abs(y-sample[1]) >= dy):
            raise ValueError('not in both boxes')
        ax.add_patch(Rectangle((x-dx, y-dy), 2*dx, 2*dy, facecolor=color, alpha=.095, edgecolor='none'))
        ax.add_patch(Rectangle((x-dx, y-dy), 2*dx, 2*dy, lw=2., edgecolor=color, facecolor='none', ls=style))
        ax.scatter([x], [y], marker=marker, color=color, s=76, edgecolor='white', lw=1.3, zorder=4)
    if sample:
        ax.plot(*sample, marker='x', mew=2., ms=10, color=INK, linestyle='none')
        ax.annotate('Fits both\n(+300, +50)', xy=sample, xytext=(359, 48), ha='left', va='center',
                    arrowprops=dict(arrowstyle='-', color=INK, shrinkB=9), color=INK, weight='bold',
                    fontsize=10.7, bbox=dict(facecolor='white', edgecolor='none', pad=1.))
    else:
        for y, text, c in [(150, '19 to 23', RUST), (-150, '18 to 24', TEAL)]:
            ax.text(-506, y, text, fontsize=11.5, color=c, va='center', weight='bold')


def plot(folder, destination):
    left, right = load(folder)
    fig = plt.figure(figsize=(16., 8.86))
    def label(x, y, text, size=12., c=INK, bold=False):
        fig.text(x, y, text, va='center', fontsize=size, color=c, weight='bold' if bold else 'normal')
    def line(x, y, u, v):
        fig.add_artist(Line2D([x, u], [y, v], lw=1., color=LINE, transform=fig.transFigure))
    label(.04, .94, 'Signs separate some circulation readings. Others still overlap.', 21.5, bold=True)
    label(.04, .88, 'Each rectangle covers the two signed changes for one pair of tracings. '
          'Both examples use the Narrow grid placement with point readings.', 12.8, MUTED)
    line(.04, .827, .96, .827)
    line(.505, .146, .505, .79)
    label(.04, .764, 'Equal sizes, different signs', 15.2, bold=True)
    label(.04, .707, 'Incompatible  ·  19 to 23', 11.3, RUST, True)
    label(.279, .707, 'Both accurate  ·  18 to 24', 11.3, TEAL, True)
    label(.538, .764, 'One reading fits either pair', 15.2, bold=True)
    label(.538, .707, 'Incompatible  ·  9 to 21', 11.3, RUST, True)
    label(.766, .707, 'Both accurate  ·  18 to 12', 11.3, TEAL, True)
    panel(fig.add_axes([.105, .286, .373, .361]), left, (-755, -406), (-275, 275),
          [-750, -650, -550, -450], [-200,-100,0,100,200])
    panel(fig.add_axes([.604, .286, .35, .361]), right, (125, 422), (-112, 112),
          [150, 200, 250, 300, 350, 400], [-100,-50,0,50,100], (300, 50))
    label(.04, .175, 'Only the far change reverses. The signed ranges separate.', 11.1, bold=True)
    label(.538, .175, 'Both differences reverse if we switch reader order.', 11.1, bold=True)
    line(.04, .131, .96, .131)
    label(.04, .088, 'Centers are marked with a square or circle. Each side of a rectangle '
          'extends four numerical allowances from its center. The axis ranges differ.', 11., MUTED)
    label(.04, .047, 'Overlap limits what can be guaranteed from the separate intervals. '
          'It does not show that two readings of one velocity map share the same error.', 11., MUTED)
    fig.savefig(destination, dpi=132, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
