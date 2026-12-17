"""Map sign reversals and inspect the narrow transition in the saved R303 fields."""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
import numpy as np


def plot(source, output):
    with np.load(source/'core.npz') as f:
        xy = 1000*f['center_m']
        ref = f['cell_reference_s']
        original = f['midpoint_one_rate_total']
        revised = f['face_two_rate_total']
    ink, muted, grid = '#132F42', '#496174', '#DDE7EC'
    blue, orange, gray = '#0068A0', '#C54A10', '#DFE8EB'
    plt.rcParams.update({'font.size': 10, 'text.color': ink, 'axes.labelcolor': muted,
                         'xtick.color': muted, 'ytick.color': muted,
                         'axes.spines.top': False, 'axes.spines.right': False,
                         'axes.edgecolor': '#ABBDC5', 'axes.titlecolor': ink})
    fig = plt.figure(figsize=(13.4, 5.45), facecolor='white')
    fig.text(.047, .898, 'Where the grid reverses the change in vorticity', size=20, weight='bold')
    fig.text(.048, .827, 'Circular vortex at one instant    /    3,560 cells    /    '
             'The remaining sign errors cluster where viscous decay gives way to growth.',
             color=muted, size=11)
    lo, hi = xy.min(), xy.max()
    h = np.median(np.diff(np.unique(xy[:, 0])))
    ix, iy = np.rint((xy-lo)/h).astype(int).T
    for i, (name, total) in enumerate([('R297 midpoint', original), ('R302 face means', revised)]):
        ax = fig.add_axes([.052+.255*i, .22, .207, .51])
        field = np.full((iy.max()+1, ix.max()+1), np.nan)
        wrong = total*ref < 0
        field[iy, ix] = np.sign(total)*wrong
        ax.imshow(field, extent=[lo-h/2, hi+h/2]*2, origin='lower', interpolation='nearest',
                  cmap=ListedColormap([blue, gray, orange]), vmin=-1, vmax=1)
        ax.set_title(f'{name}  ·  {wrong.sum()} errors', weight='bold', pad=11)
        ax.set(xticks=[-10, -5, 0, 5, 10], yticks=[-10, -5, 0, 5, 10], xlabel='x (mm)')
        if i == 0:
            ax.set_ylabel('y (mm)')
        ax.tick_params(labelsize=9, length=2)
    handles = [Patch(facecolor=c, label=s) for c, s in
               ((blue, 'False decay'), (orange, 'False growth'), (gray, 'Correct sign'))]
    fig.legend(handles=handles, loc='center', bbox_to_anchor=(.28, .05), ncol=3,
               frameon=False, handlelength=1.1, handletextpad=.5)

    ax = fig.add_axes([.603, .22, .354, .51])
    r = np.linalg.norm(xy, axis=1)
    order = np.argsort(r)
    ax.set_title('R302 face means near the transition', weight='bold', pad=11)
    ax.grid(axis='y', color=grid, linewidth=.7)
    ax.axhline(0, color=muted, lw=1)
    ax.plot(r[order], ref[order]*1000, lw=2, color=ink, label='Integrated diffusion')
    wrong = revised*ref < 0
    ax.scatter(r[~wrong], revised[~wrong]*1000, c='#849FAB', s=16, linewidths=0,
               label='Correct sign', zorder=3)
    for sign, color in [(-1, blue), (1, orange)]:
        sel = wrong & (sign*revised > 0)
        ax.scatter(r[sel], revised[sel]*1000, c=color, s=26, linewidths=.45,
                   edgecolors='white', zorder=4)
    ax.set(xlim=(8.5, 9.35), ylim=(-6.5, 6.5), xticks=np.arange(8.5, 9.36, .1),
           yticks=range(-6, 7, 2), xlabel='Distance from the axis (mm)',
           ylabel='Fractional rate (10⁻³ s⁻¹)')
    fig.legend(*ax.get_legend_handles_labels(), ncol=2, frameon=False,
               loc='center', bbox_to_anchor=(.78, .05), handletextpad=.5)
    fig.savefig(output, dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.source, args.output)
