"""R402. Two comparisons on Narrow and the error needed to close each gap."""
import argparse
from math import isclose, sqrt
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from .plot_ring_flight import BLUE, LINE
from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_order import RUST
from .plot_ring_remainder import read


POSITIONS = ('Center', 'Left', 'Right', 'Down', 'Up')
XY = ((0,0), (-1,0), (1,0), (0,-1), (0,1))


def example(folder, name):
    row, = [r for r in read(folder, name) if r['problem'] == 'pairs'
            and r['measurement'] == 'combined' and r['case'] == 'narrow' and r['width_mm'] == '0.0']
    if row['order'] != 'same':
        raise ValueError('expected saved order')
    return row


def gap(r):
    return abs(int(r['dx']) + sqrt(3)*int(r['dz']))/2


def movement(fig, text, x, y, a, b, color):
    """Show the two positions in a five-point pattern. A double circle means no change."""
    size = .078
    ax = fig.add_axes([x-.024, y-size/2, size*9.3/16.6, size])
    ax.set(xlim=(-1.4,1.4), ylim=(-1.4,1.4))
    ax.axis('off')
    ax.scatter(*zip(*XY), s=16, color=LINE)
    start, end = XY[a], XY[b]
    ax.scatter(*start, facecolor='white', edgecolor=color, lw=1.8, s=85 if a==b else 45, zorder=4)
    if a != b:
        ax.annotate('', end, start, arrowprops=dict(arrowstyle='-|>', color=color, lw=2.1,
                    mutation_scale=13, shrinkA=3, shrinkB=0), zorder=3)
    else:
        ax.scatter(*end, color=color, s=14, zorder=5)
    label = f'{POSITIONS[a]} → {POSITIONS[b].lower()}' if a != b else f'{POSITIONS[a]} both times'
    text(x+.026, y, label, 11.2)


def tracings(fig, text, old, new):
    text(.038, .773, 'Which positions recur?', 15.4, bold=True)
    for x, label in [(.038, 'Tracings'), (.196, 'Facing outline'), (.349, 'Far outline')]:
        text(x, .717, label, 11.5, MUTED, True)
    for row, y, color, title, note in [
            (old, .656, RUST, 'Earlier example', 'The far movements match. Only two facing errors remain.'),
            (new, .392, TEAL, 'New first match', 'The shared facing endpoint cancels. Six errors remain.')]:
        text(.038, y, title, 12.2, color, True)
        for k, side, label in [(1,'a','Incompatible'), (2,'b','Both accurate')]:
            start, end = int(row['first_'+side]), int(row['second_'+side])
            center = y+.028-.087*k
            text(.038, center, f'{start} → {end}', 12.1, color, True)
            text(.096, center, label, 10.9)
            movement(fig, text, .217, center, start//5, end//5, color)
            movement(fig, text, .370, center, start%5, end%5, color)
        text(.038, y-.219, note, 11.7, color, True)


def comparison(fig, text, old, new, reused):
    text(.535, .773, 'How much of the gap is left?', 15.4, bold=True)
    curves = [
        (old, int(old['weight']), MUTED, 'Earlier example, spacing saved per tracing', '--'),
        (old, int(reused['weight'])/2, RUST, 'Earlier example, coordinates reused', '-'),
        (new, int(new['weight'])/2, TEAL, 'New first match, coordinates reused', '-')]
    ax = fig.add_axes([.586, .240, .363, .323])
    ax.set(xlim=(0, .93), ylim=(0, 1.07), yticks=[0,.25,.5,.75,1], xticks=[])
    ax.spines[['top','right','left']].set_visible(False)
    ax.spines['bottom'].set_color(MUTED)
    ax.tick_params(axis='y', length=0, pad=8, labelsize=10.8, colors=MUTED)
    ax.grid(axis='y', color=LINE, lw=.8)
    ax.set_ylabel('Smallest remaining gap (µm)', color=INK, size=11.6, labelpad=8)
    ax.text(0, -.088, '0', color=MUTED, size=10.8, ha='center', va='center')
    for k, (row, rate, color, label, style) in enumerate(curves):
        distance = gap(row)
        h = distance/rate
        expected = reused['fixed_order_um'] if k == 1 else row['h_um']
        if not isclose(h, float(expected), abs_tol=1e-9):
            raise ValueError('gap does not close at the reported bound')
        y = .715-.045*k
        fig.add_artist(Line2D([.536,.564], [y,y], transform=fig.transFigure, color=color,
                              lw=2.6, ls=style))
        text(.574, y, label, 11.4, color, True)
        text(.949, y, 'h' if rate == 1 else f'{rate:g}h', 12.4, color, True, 'right')
        ax.plot([0,h], [distance,0], color=color, lw=2.6, ls=style, zorder=3)
        ax.scatter([h], [0], color=color, marker=('s','D','o')[k], s=55, clip_on=False, zorder=4)
        ax.text(h, -.088, f'{h:.3f}', color=color, size=11.5, weight='bold', ha='center', va='center')
    text(.949, .773, 'Can close', 11.2, MUTED, True, 'right')
    text(.768, .166, 'Allowed error h in each recorded spacing (µm)', 12, INK, True, 'center')


def plot(folder: Path, destination: Path):
    previous = Path(__file__).resolve().parents[1]/'docs/physics-first/r401'
    old = example(previous, 'contacts')
    new = example(folder, 'contacts')
    reused = example(folder, 'prior')
    if (old['alert'], old['accurate']) != (reused['alert'], reused['accurate']):
        raise ValueError('earlier example changed')
    if (old['first_a'],old['second_a'],old['first_b'],old['second_b']) != ('3','19','23','24'):
        raise ValueError('expected shared far movement')
    if (new['first_a'],new['second_a'],new['first_b'],new['second_b']) != ('17','21','0','23'):
        raise ValueError('expected shared facing endpoint')
    first, = [r for r in read(folder,'totals') if r['problem']=='pairs' and r['measurement']=='combined']
    if new['h_um'] != first['h_um'] or first['first_maps'] != '3':
        raise ValueError('changed first contact')
    fig = plt.figure(figsize=(16.6, 9.3))

    def text(x, y, label, size=12, color=INK, bold=False, align='left'):
        fig.text(x, y, label, ha=align, va='center', size=size, color=color,
                 weight='bold' if bold else 'normal')

    for x,y,u,v in [(.038,.832,.962,.832), (.5,.161,.5,.786), (.038,.122,.962,.122)]:
        fig.add_artist(Line2D([x,u],[y,v], transform=fig.transFigure, color=LINE, lw=1))
    text(.038, .94, 'Reusing an outline changes which tracings match first', 22, bold=True)
    text(.038, .882, 'Narrow grid, point readings. Both signed circulation changes can agree in each example. '
         'Only the recorded spacing along flight varies.', 12.4, MUTED)
    tracings(fig, text, old, new)
    comparison(fig, text, old, new, reused)
    text(.038, .078, 'Each saved coordinate can be off by h/2. Six errors can close a 1 µm gap '
         'at h = 1/3 µm, before two can close a 0.866 µm gap.', 12.4, bold=True)
    text(.038, .033, 'The same new match comes first on all three Narrow maps. '
         'These are modeled readings at a 9 mm gap. The bounds give no camera tolerance.', 11.1, MUTED)
    fig.savefig(destination, dpi=132, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder', type=Path)
    cli.add_argument('destination', type=Path)
    args = cli.parse_args()
    plot(args.folder, args.destination)
