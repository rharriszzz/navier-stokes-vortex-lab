"""Illustrate the manufactured imbalance and plot measured R295 release errors."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np


def plot(source, output):
    data = json.loads((source/'release.json').read_text())['release']
    with np.load(source/'core.npz') as f:
        x, y = f['xy_m'].T
        a, b = f['acceleration_m_s2'].T
        r = np.hypot(x, y)
        radial = (x*a+y*b)/r
        spoke = f['spoke']
        w = f['area_m2']
        control = f['radial_smooth_control']
    ink, muted, rust, blue = '#152F40', '#486276', '#BE481C', '#007888'
    plt.rcParams.update({'font.size': 11, 'text.color': ink, 'axes.labelcolor': ink,
                         'xtick.color': muted, 'ytick.color': muted})
    fig = plt.figure(figsize=(12, 5.4), facecolor='white')
    fig.text(.05, .925, 'Where the radial force balance fails', size=20, weight='bold')
    fig.text(.05, .862, 'Water disk   /   initial state   /   0.3125 mm Cartesian spacing', color=muted)
    left = fig.add_axes([.046, .19, .305, .56], aspect='equal')
    left.axis('off')
    left.set_title('Uniform rotation · one square', fontsize=12, weight='bold', pad=14)
    left.add_patch(Rectangle((0, 0), 1, 1, fc='#F5F8FA', ec=ink, lw=1.4))
    for i in (0, 1):
        left.plot([0, 1], [i, 1-i], color='#A7B7C2', lw=1.4)
        left.scatter([i, .5], [.5, i], s=68, zorder=4, color=blue)
        for j in (0, 1):
            pos = np.array([i, j])*.5+.25
            left.scatter(*pos, s=48, color=rust, zorder=4)
            left.annotate('', xy=pos+.64*(pos-.5), xytext=pos,
                          arrowprops=dict(arrowstyle='-|>', color=rust, lw=2, mutation_scale=15))
    left.set(xlim=(-.04, 1.04), ylim=(-.04, 1.04))
    fig.text(.198, .119, 'Spoke error points away from the center.', ha='center', color=rust, size=10)
    fig.text(.198, .072, 'Errors cancel in the nodal average.', ha='center', color=muted, size=10)

    ax = fig.add_axes([.455, .21, .51, .53])
    ax.set_title('Water release · area-weighted RMS by radius', fontsize=12, weight='bold', pad=18)
    bins = np.arange(31)
    for ydata, mask, color, ls, label in (
            (radial, spoke, rust, '-', 'Spokes'),
            (radial, ~spoke, blue, '-', 'Original edges'),
            (control, spoke, ink, ':', 'Spokes, smooth input')):
        den = np.histogram(1000*r[mask], bins, weights=w[mask])[0]
        num = np.histogram(1000*r[mask], bins, weights=w[mask]*ydata[mask]**2)[0]
        ax.semilogy(bins[:-1]+.5, np.sqrt(num/den), ls, lw=2.6, color=color, label=label)
    ax.axhline(.001, color=muted, ls='--', lw=1.3)
    ax.text(18, .00115, 'Core RMS limit', ha='right', color=muted, size=10)
    ax.set(xlim=(0, 30), ylim=(5e-5, .045), xlabel='Distance from axis (mm)',
           ylabel='Radial acceleration (m/s²)')
    ax.spines[['top', 'right']].set_visible(False)
    ax.spines[['left', 'bottom']].set_color('#98AAB4')
    ax.grid(axis='y', color='#DFE6EA')
    ax.legend(loc='upper right', frameon=False, fontsize=9.5)
    error_share = data['balance']['regions']['spokes']['squared_error_fraction']
    fig.text(.71, .054, f'Spokes account for {error_share:.1%} of the squared radial error.',
             ha='center', weight='bold', size=10.5)
    fig.savefig(output, dpi=160)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.source, args.output)
