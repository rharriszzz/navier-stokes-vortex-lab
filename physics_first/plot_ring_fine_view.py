"""R440. Draw the fixed outline, prescribed waves and signed-margin comparisons."""
import argparse
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np

from .plot_ring_map import INK, MUTED, RED, TEAL
from .plot_ring_square_flux import coordinates, facing, table
from .ring_fine_rules import A, SLOPES, Sample, Scale, envelope

OLD = Path(__file__).resolve().parents[1]/'docs/physics-first/r439'
GRID, PALE, BLUE, GREY = '#bdd1d9', '#e2f3f0', '#286698', '#f0f4f6'


def val(row, key):
    return float(F(row[key]))


def draw_rim(ax, folder, path, cell):
    support = [r for r in table(folder, 'support') if r['side'] == 'facing' and r['origin'] == 'peak']
    for i, row in enumerate(support):
        for j, x in enumerate(np.arange(float(row['first'])-.25, float(row['last'])+.26, .25)):
            (ax.axhline if i else ax.axvline)(x, color=GRID, linewidth=.85 if j % 2 == 0 else .35,
                                               linestyle='-' if j % 2 == 0 else ':')
    records = [r for r in table(folder, 'arcs') if r['side'] == 'facing' and r['origin'] == 'peak']
    center, _ = path(np.linspace(0, 2*np.pi, 1024))
    mid = center.mean(axis=0)
    ax.add_patch(Rectangle(cell-.25, .5, .5, fc='#fdebe1', ec=RED, lw=1.6, zorder=2))
    # t = 0.12 mm shows both possible decisions on this pass.
    node, = (r for r in table(folder, 'nodes') if F(r['t']) == F(3, 25))
    for r in records:
        p, _ = path(np.linspace(val(r, 'start'), val(r, 'stop'), 22))
        child = int(r['active']) > int(node['index'])
        ax.plot(*p.T, color='#00887a' if child else INK,
                lw=4.0 if child else 2.6, solid_capstyle='round', zorder=4)
    ax.text(*mid, 'Facing outline\nt = 0.12 mm', fontsize=11, weight='bold', ha='center', va='center',
            bbox=dict(facecolor='white', edgecolor='none', pad=4), color=INK)
    ax.set(xlim=mid[0]+np.array([-2.13, 2.13]), ylim=mid[1]+np.array([-2.13, 2.13]))


def window(ax, folder, path, cell, peak, wide):
    # Unit amplitudes. Blue arrows show direction and relative size within each panel.
    ax.add_patch(Rectangle(cell-.25, .5, .5, fc='white', ec=RED, lw=1.75))
    for i in range(2):
        (ax.axhline if i else ax.axvline)(cell[1-i], .02, .98, c=MUTED, lw=1)
    x, z = np.meshgrid(*(v+(np.arange(12)-5.5)/24 for v in cell))
    k = 4*np.pi if wide else 8*np.pi
    ax.quiver(x, z, np.sin(k*(x-peak[0])), np.sin(k*(z-peak[1])), color=BLUE,
              pivot='middle', scale_units='xy', scale=34, angles='xy', width=.005, alpha=.75)
    p, _ = path(np.pi+np.linspace(-.24, .24, 1025))
    p = p[(np.abs(p-cell) < .25).all(axis=1)]
    ax.plot(*p.T, color=INK, lw=1.6, zorder=3)
    records = [r for r in table(folder, 'means') if (val(r, 'x'), val(r, 'z')) == tuple(cell)]
    if len(records) != 4:
        raise ValueError('detail window')
    for r in records:
        x, z = cell+[val(r, 'dx'), val(r, 'dz')]
        if wide:
            u, v = (val(r, j+'_low') for j in 'xz')
            for color, w in [('white', .034), (RED, .019)]:
                ax.quiver([x], [z], [u], [v], color=color, scale=.41, width=w, pivot='middle',
                          angles='xy', scale_units='xy', headwidth=3.5, headlength=3.5, zorder=5)
        else:
            ax.text(x, z, '0', ha='center', va='center', weight='bold', color=RED, fontsize=12,
                    bbox=dict(boxstyle='circle,pad=.15', linewidth=1.1, fc='white', ec=RED))
    ax.set(xlim=cell[0]+np.array([-.26, .26]), ylim=cell[1]+np.array([-.26, .26]))


def charts(fig, folder, label):
    nodes = [Sample(*(F(r[k]) for k in ('t', 'low', 'high', 'active_low', 'active_high')))
             for r in table(folder, 'nodes')]
    ref, = (r for r in table(OLD, 'reference') if r['quantity'] == 'scale')
    scale = Scale(*(-F(float(ref[k])) for k in ('center', 'high', 'low')))
    lev, = (r for r in table(folder, 'cutoffs') if r['guarded'] == 'True' and r['test'] == 'minus')
    room, cut = val(lev, 'room'), val(lev, 'eta_safe')*1000
    wide, = (r for r in table(folder, 'contacts') if r['kind'] == 'wide' and r['side'] == 'lower')
    contact = val(wide, 'eta_high')*1000
    wave, = (r for r in table(folder, 'waves') if r['wave'] == 'wide')
    full = float(F(wave['max_high'])*SLOPES[1]*1000/F(wave['slope']))
    for left, slope in zip((.076, .559), SLOPES, strict=True):
        ax = fig.add_axes([left, .149, .393, .226])
        ax.spines[['left', 'right', 'top']].set_visible(False)
        ax.spines['bottom'].set_color(GRID)
        ax.tick_params(length=0, pad=6, labelsize=10, colors=MUTED)
        ax.set_xlabel('Allowed difference of quarter means, η (µm/s)', color=INK, labelpad=8)
        ax.grid(axis='y', color=GRID, linewidth=.7, zorder=0)
        ax.axhline(room, color=RED, ls=(0, (4, 3)), lw=1.6)
        if slope == SLOPES[0]:
            old, = (r for r in table(folder, 'comparison') if r['t'] == 'none'
                    and F(r['slope']) == slope)
            cap = F(old['guarded_high'])
            xs = [F(i, 2000) for i in range(461)]
            ys = [float(min(cap, scale.charge(envelope(nodes, x/(1000*slope*A))[1], slope)))
                  for x in xs]
            ax.set(xlim=(0, .23), ylim=(.03, .083), yticks=[.03, .04, .05, .06, .07, .08])
            ax.axvspan(0, cut, color=PALE)
            ax.plot(list(map(float, xs)), ys, lw=2.5, color=INK)
            ax.axvline(cut, lw=1.25, color=TEAL)
            ax.text(.004, .076, 'Protected', fontsize=10.5, color=TEAL, weight='bold')
            ax.text(.090, .043, 'Unresolved', color=MUTED, fontsize=11, weight='bold')
            ax.text(.224, room-.0045, 'Smaller margin', ha='right', fontsize=10, color=RED)
            ax.text(.224, .077, 'No second view', ha='right', fontsize=10, color=INK)
            ax.scatter([cut], [room], s=60, c=TEAL, edgecolors='white', zorder=5)
            ax.text(cut+.004, .0316, f'{cut:.5f}', color=TEAL, fontsize=10)
        else:
            rate = val(wide, 'strict_rate')*float(slope)
            ax.set(xlim=(.40, .54), ylim=(.048, .064), yticks=[.048, .052, .056, .060, .064])
            ax.axvspan(contact, full, color='#ffe8db', zorder=0)
            ax.plot([.4, full, .54], [rate*.4/full, rate, rate], lw=2.5, color=INK)
            ax.axvline(contact, color=RED, lw=1.2)
            ax.axvline(full, color=BLUE, lw=1.2)
            ax.scatter([contact, full], [room, rate], s=58, c=[RED, BLUE], ec='white', zorder=5)
            ax.text(.402, room+.00055, 'Smaller margin', color=RED, fontsize=10)
            ax.text(contact-.002, .04855, f'{contact:.5f}', ha='right', color=RED, fontsize=10)
            ax.text(full+.002, .04855, f'{full:.5f}', color=BLUE, fontsize=10)
            ax.text(.402, .0619, 'Below margin', color=INK, fontsize=10.5, weight='bold')
            ax.text(.537, .0621, 'Full wave', ha='right', color=BLUE, fontsize=10.5, weight='bold')
            ax.text((full+contact)/2, .0524, 'Reduced\nwave\nsuffices', ha='center',
                    fontsize=10, color=RED, weight='bold')
    label(.076, .45, 'L = 0.001 s⁻¹    |    Upper bound for every difference', 13, INK, True)
    label(.559, .45, 'L = 0.009 s⁻¹    |    What the 0.500 mm wave can do', 13, INK, True)
    label(.076, .41, 'Guarded upper bound in percentage points', 10.5, MUTED)
    label(.559, .41, 'Guarded example in percentage points, near the limit', 10.5, MUTED)


def plot(folder, destination):
    fig = plt.figure(figsize=(14.3, 10.4), facecolor='white')

    def label(x, y, content, size=11, color=INK, bold=False, align='left'):
        fig.text(x, y, content, ha=align, va='center', fontsize=size, color=color,
                 weight='bold' if bold else 'normal')

    label(.046, .95, 'What can four smaller squares reveal?', 23, INK, True)
    label(.047, .906, '9 mm gap    •    220 unchanged vector averages    •    880 hypothetical quarter averages'
          '    •    Both outlines fixed', 12, MUTED)
    peak, path = facing(OLD)
    cell = coordinates(table(OLD, 'local')[0])
    for i, (center, head) in enumerate(zip((.184, .50, .816),
                                           ('Which bound is tighter?', '0.500 mm wave', '0.250 mm wave'))):
        label(center, .842, head, 14, INK, True, 'center')
        ax = fig.add_axes([center-.135, .55, .27, .267])
        ax.set_aspect('equal')
        ax.set_axis_off()
        if i:
            window(ax, folder, path, cell, peak, i == 1)
        else:
            draw_rim(ax, folder, path, cell)
    label(.184, .518, 'Teal uses quarters, navy uses full squares.', 10.7, TEAL, False, 'center')
    label(.50, .518, 'Red arrows show the four means.', 10.7, RED, False, 'center')
    label(.816, .518, 'Every quarter mean is zero.', 10.7, RED, False, 'center')
    charts(fig, folder, label)
    label(.047, .036, 'The two charts use different scales. The right chart gives one example.'
          ' Excluding it leaves other differences possible.', 11, MUTED)
    fig.savefig(destination, dpi=155, metadata={'Software': 'R440'})
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
