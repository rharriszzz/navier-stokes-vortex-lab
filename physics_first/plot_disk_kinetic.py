"""Plot R298 oblique shear errors from the saved measurements."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def plot(source, output):
    levels = json.loads(source.read_text())['waves']['oblique']['levels']
    n = np.array([row['n'] for row in levels])
    ink, muted, grid = '#142F44', '#496174', '#DCE5EB'
    blue, orange = '#12618B', '#B94114'
    plt.rcParams.update({'font.size': 10, 'text.color': ink, 'axes.labelcolor': muted,
                         'xtick.color': muted, 'ytick.color': muted,
                         'axes.spines.top': False, 'axes.spines.right': False,
                         'axes.edgecolor': '#AABCC5'})
    fig = plt.figure(figsize=(11.5, 5.3), facecolor='white')
    fig.text(.056, .91, 'Tilting the flow exposes a larger sideways force', size=18, weight='bold')
    fig.text(.057, .844, 'Parallel layers on a periodic square     /     Wavevector (3, 4)     /     '
             'Both errors should vanish.', size=11, color=muted)
    for i, (key, title) in enumerate([('vector_rms', 'Acceleration RMS'),
                                       ('curl_rms', 'Curl of acceleration RMS')]):
        ax = fig.add_axes([.085+.49*i, .225, .374, .485])
        ax.set_title(title, weight='bold', pad=12)
        ax.set_xscale('log', base=2)
        ax.set_yscale('log')
        ax.grid(axis='y', color=grid, linewidth=.8)
        ax.minorticks_off()
        ax.set(xticks=n, xticklabels=n, xlim=(28, 584), xlabel='Cells per side')
        ax.tick_params(length=2, pad=5)
        for field, color, marker, label in [('R297', blue, 'o', 'R297'),
                                             ('candidate_acceleration', orange, 's', 'R298')]:
            y = np.array([row[field][key] for row in levels])
            ax.plot(n, y, color=color, marker=marker, lw=2.1, ms=6,
                    label=label, markeredgecolor='white', markeredgewidth=.8)
        ratio = levels[-1]['candidate_acceleration'][key] / levels[-1]['R297'][key]
        if i == 0:
            ax.set(ylim=(.0015, 6), yticks=[.003, .01, .03, .1, .3, 1, 3],
                   yticklabels=['0.003', '0.01', '0.03', '0.1', '0.3', '1', '3'])
            ax.legend(loc='lower left', frameon=False, handlelength=2.4)
            note = f'At {n[-1]}², R298 gives {ratio:.2f} times the acceleration.'
        else:
            ax.set(ylim=(.00032, 70), yticks=[.001, .01, .1, 1, 10],
                   yticklabels=['0.001', '0.01', '0.1', '1', '10'])
            note = f'At {n[-1]}², R298 gives 1/{1/ratio:.0f} of the curl.'
        fig.text(.272+.49*i, .052, note, ha='center', weight='bold', size=11)
    fig.savefig(output, dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.source, args.output)
