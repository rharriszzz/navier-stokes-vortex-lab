"""Compare the R296 and R297 sign maps and the predicted angular dependence."""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
import numpy as np


def plot(previous, source, output):
    with np.load(previous/'core.npz') as old, np.load(source/'core.npz') as f:
        np.testing.assert_array_equal(old['cell_id'], f['cell_id'])
        xy = f['center_m']*1e3
        reference = f['cell_reference_s']
        totals = (old['sampled_rate_total'], f['rate_total'])
        measured, prediction = f['rate_advection'], f['leading_advection_s']
    ink, muted, grid = '#142F44', '#496174', '#DCE5EB'
    blue, orange, gray = '#106899', '#CA521C', '#DEE7EB'
    plt.rcParams.update({'font.size': 10, 'text.color': ink, 'axes.labelcolor': muted,
                         'xtick.color': muted, 'ytick.color': muted,
                         'axes.spines.top': False, 'axes.spines.right': False,
                         'axes.edgecolor': '#AABCC5'})
    fig = plt.figure(figsize=(13.2, 5.4), facecolor='white')
    fig.text(.045, .901, 'Where the square grid changes the sign of vorticity growth',
             size=19, weight='bold')
    fig.text(.046, .831, 'Smooth vortex at release     /     3,560 strong cells     /     '
             'Each colored square has the wrong sign relative to viscous diffusion.',
             color=muted, size=11)
    x, y = xy.T
    axis = np.unique(x)
    h = np.median(np.diff(axis))
    extent = [axis.min()-h/2, axis.max()+h/2]*2
    ix, iy = np.rint((xy-axis.min())/h).astype(int).T
    for i, (title, rate) in enumerate(zip(('Constrained spokes', 'Cartesian edges'), totals)):
        ax = fig.add_axes([.054+.258*i, .216, .211, .515])
        wrong = np.sign(rate)*(rate*reference < 0)
        field = np.full((len(axis), len(axis)), np.nan)
        field[iy, ix] = wrong
        ax.imshow(field, extent=extent, origin='lower', interpolation='nearest',
                  cmap=ListedColormap([blue, gray, orange]), vmin=-1, vmax=1)
        ax.set_title(f'{title}  ·  {np.count_nonzero(wrong)} errors', weight='bold', pad=11)
        ax.set(xticks=[-10, -5, 0, 5, 10], yticks=[-10, -5, 0, 5, 10], xlabel='x (mm)')
        if i == 0:
            ax.set_ylabel('y (mm)')
        ax.tick_params(labelsize=9, length=2)
    handles = [Patch(facecolor=c, label=s) for c, s in
               ((blue, 'False decay'), (orange, 'False growth'), (gray, 'Correct sign'))]
    fig.legend(handles=handles, loc='center', bbox_to_anchor=(.285, .05), ncol=3,
               frameon=False, handlelength=1.1, handletextpad=.5)

    ax = fig.add_axes([.61, .216, .35, .515])
    angle = np.degrees(np.arctan2(y, x)) % 360
    ring = np.flatnonzero(abs(np.hypot(x, y)-10) < .1)
    ring = ring[np.argsort(angle[ring])]
    ax.set_title('Advection error near the 10 mm radius', weight='bold', pad=11)
    ax.grid(axis='y', color=grid, linewidth=.7)
    ax.axhline(0., color=muted, lw=.95)
    ax.plot(angle[ring], prediction[ring], color=orange, lw=2.2, label='Predicted from grid spacing')
    ax.scatter(angle[ring], measured[ring], s=11, c=ink, linewidths=0, zorder=3, label='Measured')
    ticks = np.arange(0, 361, 45)
    ax.set(xticks=ticks, xticklabels=[f'{v}°' for v in ticks], xlim=(0, 360),
           yticks=[-.02, -.01, 0., .01, .02], ylim=(-.023, .023),
           xlabel='Angle around the vortex', ylabel='Fractional rate (s⁻¹)')
    ax.tick_params(labelsize=9, length=2)
    fig.legend(*ax.get_legend_handles_labels(), ncol=2, frameon=False,
               loc='center', bbox_to_anchor=(.785, .05), handletextpad=.5)
    fig.savefig(output, dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('previous', type=Path)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.previous, args.source, args.output)
