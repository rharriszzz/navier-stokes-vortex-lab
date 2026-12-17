"""Compare the two leading offsets with measured mixed-shear accelerations."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def plot(source, output):
    mix = json.loads(source.read_text())['mixture']
    m, n = mix['mode']
    s = (m*n/(m*m+n*n))**2
    x = np.linspace(0, 2*np.pi, 501)
    r = mix['amplitude']
    mean = s*(1+4*r*r)/24
    local = mean + s*r*(9*np.cos(x)-np.cos(3*x))/48
    ink, muted, grid = '#142F44', '#496174', '#DCE5EB'
    blue, orange = '#12618B', '#B94114'
    plt.rcParams.update({'font.size': 10, 'text.color': ink, 'axes.labelcolor': muted,
                         'xtick.color': muted, 'ytick.color': muted, 'legend.frameon': False,
                         'axes.spines.top': False, 'axes.spines.right': False,
                         'axes.edgecolor': '#AABCC5'})
    fig = plt.figure(figsize=(11.6, 5.2), facecolor='white')
    fig.text(.048, .90, 'A second wave exposes the sideways force', size=18, weight='bold')
    fig.text(.049, .829, 'Speed  sin ξ + ⅓ sin 2ξ     /     Tilted parallel layers     /     '
             'The exact acceleration is zero everywhere.', color=muted, size=11)
    ax = fig.add_axes([.081, .226, .36, .47])
    ax.set_title('Offset required at order (κh)²', pad=13, weight='bold')
    ax.grid(axis='y', color=grid)
    ax.plot(x, local, lw=2.6, color=orange)
    ax.axhline(mean, color=blue, lw=2, ls='--')
    ax.set(xlim=(0, 2*np.pi), xticks=np.linspace(0, 2*np.pi, 5),
           xticklabels=['0', 'π/2', 'π', '3π/2', '2π'], xlabel='Phase ξ',
           ylim=(-.001, .03), yticks=[0, .01, .02, .03])
    ax.tick_params(length=2, pad=6)
    ax = fig.add_axes([.586, .226, .37, .47])
    ax.set_title('Acceleration RMS after mass inversion', pad=13, weight='bold')
    ax.grid(axis='y', color=grid)
    ax.set_xscale('log', base=2)
    ax.set_yscale('log')
    levels = mix['levels']
    cells = [row['n'] for row in levels]
    for key, color, marker, style, label in [
            ('local_rms', orange, 's', '-', 'Local formula that works for one sine'),
            ('global_rms', blue, 'o', '--', 'One constant for the whole domain')]:
        ax.plot(cells, [row[key] for row in levels], marker=marker, color=color, ls=style,
                lw=2.2, ms=7, markeredgecolor='white', label=label)
    ax.minorticks_off()
    ax.set(xticks=cells, xticklabels=cells, xlim=(55, 590), xlabel='Cells per side',
           ylim=(.00008, 1), yticks=[.0001, .001, .01, .1, 1],
           yticklabels=['0.0001', '0.001', '0.01', '0.1', '1'])
    ax.tick_params(length=2, pad=6)
    fig.legend(*ax.get_legend_handles_labels(), loc='center', bbox_to_anchor=(.5, .045),
               ncol=2, handlelength=3, columnspacing=4, fontsize=11)
    fig.savefig(output, dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.source, args.output)
