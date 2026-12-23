"""Show the archived core shape and fixed-circulation area changes from R340."""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from scipy.interpolate import RectBivariateSpline


def plot(folder: Path, destination: Path):
    table = np.genfromtxt(folder/'series.csv', names=True, delimiter=',')
    data = {f: table[table['fraction'] == f] for f in (.25, .5, .75)}
    base = Path('docs/physics-first/ring-evolution')
    with (base/'n16_L80_s4.csv').open() as stream:
        ridge = [(float(x['ridge_r']), float(x['ridge_z'])) for x in csv.DictReader(stream)]

    ink, muted, teal, rust = '#173246', '#4b6274', '#007467', '#ab4617'
    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 5.3), width_ratios=[1, 1.29])
    fig.subplots_adjust(left=.045, right=.84, top=.71, bottom=.225, wspace=.24)
    fig.text(.045, .89, 'One ring spreads at different rates across its core',
             fontsize=19, weight='bold', color=ink)
    fig.text(.045, .81, 'Each boundary encloses a fixed share of the original circulation. '
             'The half-circulation area grew from 8.730 to 8.844 mm².', fontsize=11, color=muted)
    title = dict(loc='left', fontsize=12, weight='bold', color=ink, pad=13)
    left.set_title('Half the circulation  ·  peaks aligned', **title)
    cmap = LinearSegmentedColormap.from_list('spin', ['#f5f9f9', '#b6dedc', '#267c7a'])
    # Display the signed field at 20 ms. The grid here is only for drawing.
    x = np.linspace(-3.15, 3.15, 631)
    y = np.linspace(-2.40, 2.40, 481)
    with np.load(base/'n16_L80_s4_fields.npz') as archive:
        values = archive['fields']
        for j, color, line in [(40, ink, '-'), (0, rust, '--')]:
            r, z = ridge[j]
            field = RectBivariateSpline(archive['r_m'], archive['z_m'], values[j, 2], kx=5, ky=5)
            w = field(r+.001*x, z+.001*y).T
            if j == 40:
                left.imshow(w, origin='lower', cmap=cmap, extent=(-3.155, 3.155, -2.405, 2.405))
            left.contour(x, y, w, [data[.5]['level_s'][j]], colors=color,
                         linewidths=1.9, linestyles=line)
    left.plot(0, 0, '+', ms=9, color='white', mew=1.6)
    left.set(xticks=[], yticks=[])
    left.plot([-2.85, -1.85], [-2.08, -2.08], lw=2, color=ink)
    left.text(-2.35, -1.90, '1 mm', ha='center', color=ink, fontsize=9)
    left.legend(handles=[Line2D([], [], color=rust, ls='--', lw=2, label='Release'),
                         Line2D([], [], color=ink, lw=2, label='20 ms')],
                bbox_to_anchor=(.5, -.04), loc='upper center', ncol=2, frameon=False,
                labelcolor=muted, fontsize=10)

    right.set_title('Area change since release (%)', **title)
    right.set(xlim=(0, 20.45), ylim=(-.025, 2.09), xticks=np.arange(0, 21, 5),
              yticks=np.arange(0, 2.1, .5))
    right.tick_params(length=0, pad=7, colors=muted)
    right.grid(axis='y', color='#dbe4e8', lw=.8)
    right.set_xlabel('Time (ms)', color=muted, labelpad=6)
    for f, color in [(.25, rust), (.5, teal), (.75, ink)]:
        times = data[f]['time_s']*1000
        area = data[f]['area_change_pct']
        right.plot(times, area, color=color, lw=3 if f == .5 else 1.8)
        right.scatter(times[::5], area[::5], s=24, edgecolor='white', linewidth=.65,
                      facecolor=color, zorder=3, clip_on=False)
        right.text(20.8, area[-1], f'{f:.0%}    +{area[-1]:.2f}%', va='center',
                   color=color, weight='bold', fontsize=10.5)
    for ax in (left, right):
        ax.spines[:].set_visible(False)
    fig.text(.045, .035, 'Darker shading shows stronger rotation at 20 ms. '
             'The curves use all 41 saved sections of one isolated ring.', color=muted, fontsize=10)
    fig.savefig(destination, dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
