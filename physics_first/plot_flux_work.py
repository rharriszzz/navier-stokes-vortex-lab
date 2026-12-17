"""Compare false vorticity change and net power on the same R300 inputs."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def plot(current: Path, previous: Path, output: Path) -> None:
    report = json.loads(current.read_text())
    old = json.loads(previous.read_text())
    row = report['shear_levels']['mixture'][-1]
    n = row['n']

    def curve(data, key):
        probe = next(p for p in data['probes'] if p['n'] == n and p['direction'] == 1)
        pairs = probe['pairs']
        eps = np.array([p['epsilon'] for p in pairs])
        x = np.r_[-eps, 0., eps[::-1]]
        y = [key(p['minus']) for p in pairs] + [key(probe['base'])]
        y.extend(key(p['plus']) for p in pairs[::-1])
        return 1000*x, 1000*np.array(y)

    ink, muted, grid = '#142F44', '#455F72', '#DFE6EA'
    blue, orange = '#096F95', '#BC461C'
    style = {'font.size': 10, 'text.color': ink, 'axes.labelcolor': muted,
             'xtick.color': muted, 'ytick.color': muted, 'legend.frameon': False,
             'axes.spines.top': False, 'axes.spines.right': False, 'axes.edgecolor': '#ACBBC5'}
    with plt.rc_context(style):
        fig = plt.figure(figsize=(12, 5.9), facecolor='white')
        fig.text(.043, .905, 'Energy balances even when the grid changes the local spin',
                 size=17, weight='bold')
        fig.text(.045, .837, f'Tilted layers with two waves     /     {n} × {n} grid     /     '
                 'Dimensionless, instantaneous measurements', color=muted, size=11)
        left = fig.add_axes([.084, .257, .367, .444])
        right = fig.add_axes([.583, .257, .372, .444])
        for ax in (left, right):
            ax.grid(axis='y', color=grid)
            ax.tick_params(length=2, pad=5)
            ax.set_axisbelow(True)
        left.set_title('Spurious change in vorticity', weight='bold', pad=16)
        phase = np.linspace(0, 2*np.pi, 601)
        for data, color, ls in [(row, blue, '-'), (row['R300']['split'], orange, '--')]:
            values = sum(a*np.cos(j*phase) for j, a in enumerate(data['curl_cos'], 1))
            left.plot(phase, values, color=color, lw=2.2, ls=ls)
        left.set(xlim=(0, 2*np.pi), xticks=np.linspace(0, 2*np.pi, 5),
                 xticklabels=['0', 'π/2', 'π', '3π/2', '2π'], xlabel='Phase across the layers',
                 ylabel='Curl of acceleration', ylim=(-1.65, 1.78))
        right.set_title('Net power under opposite disturbances', weight='bold', pad=16)
        right.axvline(0, color=grid, lw=1.)
        right.plot(*curve(report, lambda s: s['net']), color=blue, lw=2.2,
                   marker='o', ms=6, mec='white', label='R294 momentum flux')
        right.plot(*curve(old, lambda s: s['split']['work']), color=orange, lw=2.,
                   marker='s', ls='--', ms=6, mec='white', label='R300 separate formulas')
        right.set(xlim=(-17, 17), xticks=[-16, -8, 0, 8, 16], ylim=(-1., 1.),
                  yticks=[-1., -.5, 0., .5, 1.], xlabel='Disturbance amplitude  (×10⁻³)',
                  ylabel='Rate of change of kinetic energy  (×10⁻³)')
        fig.legend(*right.get_legend_handles_labels(), loc='center', bbox_to_anchor=(.5, .112),
                   ncol=2, fontsize=11, columnspacing=3)
        fig.text(.5, .035, 'Both quantities should be zero. The left panel uses the undisturbed flow.',
                 ha='center', color=muted, size=10.5)
        fig.savefig(output, dpi=150)
        plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('current', type=Path)
    parser.add_argument('previous', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.current, args.previous, args.output)
