"""Plot the measured half-circulation area balance from the two signed terms."""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def plot(folder: Path, destination: Path):
    table = np.genfromtxt(folder/'balance.csv', names=True, delimiter=',')
    series = table[table['fraction'] == .5]
    time = 1000*series['time_s']
    ink, muted, teal, rust = '#153149', '#455f74', '#00766d', '#b34817'
    fig, (left, right) = plt.subplots(1, 2, figsize=(12.8, 5.9))
    fig.subplots_adjust(left=.066, right=.91, top=.72, bottom=.225, wspace=.56)
    fig.text(.04, .89, 'Inward flow slowed the spread of one vortex ring',
             color=ink, fontsize=20, weight='bold')
    fig.text(.04, .81, 'The boundary encloses half the original circulation. '
             'Viscosity spread the rotation slightly faster as the ring moved.',
             color=muted, fontsize=11.5)

    title = dict(loc='left', fontsize=13, weight='bold', color=ink, pad=14)
    left.set_title('Area rate (mm²/s)', **title)
    left.set(ylim=(-6.5, 10.2), yticks=[-6, -3, 0, 3, 6, 9])
    left.axhline(0, color='#9baeb8', lw=1)
    for key, label, color in [('viscous_rate', 'Viscosity', teal),
                              ('flow_rate', 'Flow', rust), ('rate', 'Net', ink)]:
        rate = series[key]
        left.plot(time, rate, lw=2.8, color=color)
        left.text(20.7, rate[-1], f'{label}\n{rate[-1]:+.2f}'.replace('-', '−'),
                  va='center', weight='bold', fontsize=10.5, color=color)
    # Area differences provide an independent rate check. Avoid covering the end labels.
    left.scatter(time[::5], series['slope'][::5], s=32, edgecolor=ink, facecolor='white',
                 linewidth=1.4, zorder=3, clip_on=False)
    left.scatter([1.1], [-5.2], s=32, edgecolor=ink, facecolor='white', linewidth=1.4)
    left.text(1.9, -5.2, 'Slope from areas', color=muted, fontsize=10, va='center')

    right.set_title('Area change since release (%)', **title)
    right.set(ylim=(-.05, 2.18), yticks=np.arange(0, 2.1, .5))
    right.fill_between(time, series['constant'], series['observed'], color='#f9e8dc')
    right.plot(time, series['constant'], lw=2.2, ls=(0, (4, 2)), color=muted)
    right.plot(time, series['total'], lw=2.9, color=ink)
    right.scatter(time[::5], series['observed'][::5], s=32, edgecolor=ink, facecolor='white',
                  linewidth=1.4, zorder=3, clip_on=False)
    right.text(20.7, series['constant'][-1], f"{series['constant'][-1]:.3f}%",
               weight='bold', color=muted, va='center', fontsize=11)
    right.text(20.7, series['observed'][-1], f"{series['observed'][-1]:.3f}%",
               weight='bold', color=ink, va='center', fontsize=11)
    right.text(3.4, 1.78, 'Constant initial rate', fontsize=10.5, color=muted, va='center')
    right.plot([.6, 2.8], [1.78]*2, ls=(0, (4, 2)), lw=2.2, color=muted)
    right.text(11.1, .62, 'Flow + viscosity', weight='bold', fontsize=10.5, color=ink)
    right.scatter([11.4], [.375], s=32, edgecolor=ink, facecolor='white', linewidth=1.4, zorder=5)
    right.text(12.1, .375, 'Saved areas', fontsize=10.5, va='center', color=muted)
    right.annotate('', (19.6, 1.95), (19.6, 1.31),
                   arrowprops=dict(arrowstyle='<->', color=rust, linewidth=1.4))
    gap = -series['observed_delta'][-1]
    right.text(19.2, 1.405, f'{gap:.3f} pp', ha='right', va='center', fontsize=10, weight='bold', color=rust)
    for axis in (left, right):
        axis.spines[:].set_visible(False)
        axis.set(xlim=(0, 20.3), xticks=np.arange(0, 21, 5))
        axis.grid(axis='y', color='#d9e3e9', lw=.8)
        axis.set_axisbelow(True)
        axis.tick_params(length=0, pad=7, colors=muted)
        axis.set_xlabel('Time (ms)', color=muted, labelpad=7)
    fig.text(.04, .042, 'At 20 ms, flow removed 0.741 percentage points (pp) of growth. '
             'The rise in viscous spreading added back 0.030 points.',
             color=ink, fontsize=11)
    fig.savefig(destination, dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
