"""Map instantaneous strong-cell vorticity changes for the R296 smooth control."""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, ListedColormap, TwoSlopeNorm
import numpy as np


def plot(source, output):
    with np.load(source/'core.npz') as f:
        xy = 1e3*f['center_m']
        theory = f['cell_reference_s']
        calculated = f['sampled_rate_total']
    wrong = np.sign(calculated)*(calculated*theory < 0)
    n = np.count_nonzero(wrong)
    x, y = xy.T
    axis = np.unique(x)
    h = np.median(np.diff(axis))
    extent = [axis.min()-h/2, axis.max()+h/2]*2
    ix, iy = np.rint((xy-axis.min())/h).astype(int).T
    ink, muted = '#142F44', '#486276'
    blue, orange, gray = '#126397', '#BC4716', '#DFE6E9'
    rates = LinearSegmentedColormap.from_list('rates', ['#084370', '#58A4C7', '#F6F5EF',
                                                        '#F19B54', '#A82D0A'])
    norm = TwoSlopeNorm(vmin=-.06, vcenter=0., vmax=.09)
    plt.rcParams.update({'font.size': 11, 'text.color': ink, 'axes.labelcolor': muted,
                         'xtick.color': muted, 'ytick.color': muted})
    fig = plt.figure(figsize=(12, 5.8), facecolor='white')
    fig.text(.048, .913, f'The predicted change has the wrong sign in {n:,} of {len(x):,} cells',
             weight='bold', size=19)
    fig.text(.049, .848, 'Smooth rotating water at release   /   Strong core only   /   '
             'Blue indicates decreasing vorticity, orange increasing', color=muted)
    cases = [('Viscous reference', theory), ('Constrained spokes', calculated),
             ('Where the signs differ', wrong)]
    for i, (title, values) in enumerate(cases):
        image = np.full((len(axis), len(axis)), np.nan)
        image[iy, ix] = values
        ax = fig.add_axes([.058+.322*i, .243, .258, .49])
        if i < 2:
            m = ax.imshow(image, extent=extent, origin='lower', interpolation='nearest',
                          cmap=rates, norm=norm)
        else:
            ax.imshow(image, extent=extent, origin='lower', interpolation='nearest',
                      cmap=ListedColormap([blue, gray, orange]), vmin=-1, vmax=1)
        ax.set_title(title, size=12, weight='bold', pad=10)
        ax.set(xticks=[-10, -5, 0, 5, 10], yticks=[-10, -5, 0, 5, 10])
        ax.tick_params(labelsize=9, length=2)
        ax.spines[['top', 'right']].set_visible(False)
        ax.spines[['bottom', 'left']].set_color('#AEBDC4')
        if i == 0:
            ax.set_ylabel('y (mm)')
        ax.set_xlabel('x (mm)', fontsize=10, labelpad=2)

    bar = fig.colorbar(m, cax=fig.add_axes([.117, .109, .461, .026]), orientation='horizontal',
                       ticks=[-.06, -.03, 0, .03, .06, .09])
    bar.outline.set_visible(False)
    bar.ax.tick_params(labelsize=9, length=2)
    bar.set_label('Fractional vorticity rate (s⁻¹)', fontsize=10)
    for i, (color, label) in enumerate(((blue, 'false decreases'), (orange, 'false increases'))):
        count = np.count_nonzero(wrong == 2*i-1)
        fig.text(.831, .111-i*.049, f'{count:,} {label}', color=color, ha='center', weight='bold')
    fig.savefig(output, dpi=155)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.source, args.output)
