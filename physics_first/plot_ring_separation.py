"""R400. Show the measured movements and the finite levels of projected separation."""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from .plot_ring_flight import LINE, arrow
from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_order import RUST
from .plot_ring_remainder import read

POSITIONS = [(0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)]


def motion(ax, first, second, color):
    """The five permitted positions, a hollow start and an arrow to the end."""
    ax.set(xlim=(-1.33, 1.33), ylim=(-1.33, 1.33), aspect='equal')
    ax.axis('off')
    ax.plot([-1, 1], [0, 0], lw=1.1, color=LINE)
    ax.plot([0, 0], [-1, 1], lw=1.1, color=LINE)
    ax.scatter(*zip(*POSITIONS), s=42, c=LINE, zorder=2)
    a, b = POSITIONS[first], POSITIONS[second]
    ax.scatter(*a, s=84, facecolor='white', edgecolor=color, lw=2.1, zorder=4)
    if a == b:
        ax.scatter(*a, s=13, color=color, zorder=5)
    else:
        arrow(ax, a, b, color, 2.5, 17)
    return b[0]-a[0], b[1]-a[1]


def example(fig, text, rows):
    """Display both outline motions using the same x and z axes on every cross."""
    for x, label in [(.049, 'Tracings'), (.215, 'Facing'), (.315, 'Far'), (.441, 'Facing − far')]:
        text(x, .671, label, 11.7, MUTED, True, 'left' if x == .049 else 'center')
    for r, y, color, title in zip(rows, (.551, .356), (RUST, TEAL),
                                   ('Incompatible', 'Both accurate'), strict=True):
        i, j = int(r['first']), int(r['second'])
        text(.049, y+.025, title, 12.6, color, True)
        text(.049, y-.022, f'{i}  →  {j}', 12.2)
        for x, a, b, side in zip((.215, .315), divmod(i, 5), divmod(j, 5), ('facing', 'far'), strict=True):
            axis = fig.add_axes([x-.043, y-.077, .086, .154])
            actual = motion(axis, a, b, color)
            if actual != (int(r[side+'_dx']), int(r[side+'_dz'])):
                raise ValueError('movement mismatch')
        value = float(r['projection_um'])
        text(.441, y, f'{value:+.3f} µm'.replace('-', '−'), 14.2, color, True, 'center')


def strip(ax, levels, problem):
    pair = problem == 'pairs'
    rows = [r for r in levels if r['problem'] == problem]
    if pair:
        groups = [('accurate', TEAL, 'o', 'accurate pairs'), ('alerts', RUST, 's', 'incompatible')]
        ticks = [i*.5 for i in range(8)]
        xlim = (-.17, 3.65)
    else:
        groups = [('alerts', RUST, 's', 'misses'), ('accurate', TEAL, 'o', 'passes')]
        ticks = [i*.5 for i in range(-3,4)]
        xlim = (-1.97, 1.97)
    ax.set(xlim=xlim, ylim=(-.08, 1.18), yticks=[])
    ax.set_xticks(ticks, [f'{x:g}'.replace('-', '−') for x in ticks])
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=1, colors=MUTED, labelsize=10.6)
    ax.axhline(.23, lw=1, color=LINE, zorder=0)
    for x in ticks:
        ax.plot([x,x], [.12,.23], lw=1, color=LINE, zorder=0)
    edges = []
    for k, (name, color, shape, label) in enumerate(groups):
        values = sorted({float(r['level_um']) for r in rows if int(r[name])})
        if len(values)*10 != sum(bool(int(r[name])) for r in rows):
            raise ValueError('levels vary between maps')
        n = sum(int(r[name]) for r in rows)
        a, b = values[0], values[-1]
        edges.append(b if k == 0 else a)
        ax.scatter(values, [.23]*len(values), marker=shape, s=82, color=color, zorder=4)
        offset = .088 if pair and k == 1 else 0
        ax.text((a+b)/2 + offset, .63, f'{n:,} {label}', color=color, va='center', ha='center',
                weight='bold', size=11.6)
    a, b = edges
    if a >= b:
        raise ValueError('groups overlap')
    for x in edges:
        ax.plot([x,x], [.26,.93], lw=1.1, color=MUTED, ls=(0,(2,2)), zorder=1)
    ax.annotate('', (a,.87), (b,.87), arrowprops=dict(arrowstyle='<->', lw=1.5, color=INK,
                                                      mutation_scale=13, shrinkA=0, shrinkB=0))
    ax.text((a+b)/2, .98, f'{b-a:.3f} µm', ha='center', va='bottom', size=12, weight='bold', color=INK)


def plot(folder: Path, destination: Path):
    levels = read(folder, 'levels')
    records = {r['id']:r for r in read(folder, 'readings') if r['problem']=='pairs'}
    contact, = [r for r in read(folder, 'links') if (r['problem'], r['case'], r['width_mm'],
                r['link']) == ('pairs','narrow','0.0','18')]
    rows = [records[contact[k]] for k in ('alert', 'accurate')]
    if [r['id'] for r in rows] != ['1285','1500'] or contact['orientation'] != 'same':
        raise ValueError('example changed')

    fig = plt.figure(figsize=(16.6, 9.3))

    def text(x, y, s, size=12, color=INK, bold=False, align='left'):
        fig.text(x, y, s, ha=align, va='center', size=size, color=color,
                 weight='bold' if bold else 'normal')

    def line(x, y, u, v):
        fig.add_artist(Line2D([x,u], [y,v], transform=fig.transFigure, color=LINE, lw=1))

    gaps = read(folder, 'gaps')
    nearest = {p: min(float(r['gap_um']) for r in gaps
                      if r['problem'] == p and r['pool'] == 'circulation') for p in ('pairs', 'original')}
    total = sum(int(r['count']) for r in gaps if r['problem'] == 'pairs' and r['pool'] == 'circulation')
    if not all(nearest.values()) or float(contact['gap_um']) != nearest['pairs']:
        raise ValueError('changed minimum')
    text(.038, .94, f'The change in outline spacing separates all {total} possible circulation matches', 21, bold=True)
    text(.038, .883, 'Trace the same image twice. Measure how far the facing outline moves along flight, then subtract '
         'the far outline’s movement along that axis.', 12.5, MUTED)
    line(.038, .835, .962, .835)
    text(.038, .787, 'The smallest gap on the Narrow point map', 15.5, bold=True)
    text(.038, .737, 'Both records can give circulation changes of 0 and −210.223 µm²/s.', 11.7, MUTED)
    example(fig, text, rows)
    text(.038, .241, 'Open circles mark the start. A dot inside means no motion.', 11.4, MUTED)
    text(.038, .199, 'Flight is 30° from vertical. A 1 µm step up projects to +0.866 µm along flight.', 11.4, MUTED)
    line(.52, .195, .52, .79)
    text(.545, .787, 'Position alone separates the two groups', 15.5, bold=True)
    text(.545, .737, 'Each mark is one distinct value seen on all ten maps.', 11.7, MUTED)
    text(.545, .669, 'Two tracings   ·   Magnitude of change (µm)', 12.8, bold=True)
    strip(fig.add_axes([.548, .497, .412, .136]), levels, 'pairs')
    text(.545, .409, 'Known original   ·   Signed change (µm)', 12.8, bold=True)
    strip(fig.add_axes([.548, .237, .412, .136]), levels, 'original')
    line(.038, .16, .962, .16)
    text(.038, .11, f"Among records that can match in circulation, the smallest gaps are {nearest['pairs']:.3f} µm "
         f"for two tracings and {nearest['original']:.3f} µm with a known original.", 12, bold=True)
    text(.038, .057, 'Modeled 9 mm release. Each outline can stay put or move 1 µm left, right, up or down. '
         'These finite comparisons give no instrument tolerance.', 11.4, MUTED)
    fig.savefig(destination, dpi=132, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder', type=Path)
    cli.add_argument('destination', type=Path)
    options = cli.parse_args()
    plot(options.folder, options.destination)
