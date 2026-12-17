"""Plot R300 shear errors and work measured from both independent tendencies."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def plot(source: Path, output: Path) -> None:
    report = json.loads(source.read_text())
    rows = report['shear_levels']['mixture']
    n = [row['n'] for row in rows]
    probe = next(p for p in report['probes'] if p['direction'] == 1 and p['n'] == n[-1])
    pairs = probe['pairs']
    eps = np.array([p['epsilon'] for p in pairs])
    x = np.r_[-eps, 0., eps[::-1]]

    def measured(label):
        return 1e3*np.array([p['minus'][label]['work'] for p in pairs] +
                            [probe['base'][label]['work']] +
                            [p['plus'][label]['work'] for p in pairs[::-1]])

    ink, muted, grid = '#142F44', '#455F72', '#DFE6EA'
    blue, orange, gray = '#096F95', '#BC461C', '#596D7D'
    style = {'font.size': 10, 'text.color': ink, 'axes.labelcolor': muted,
             'xtick.color': muted, 'ytick.color': muted, 'legend.frameon': False,
             'axes.spines.top': False, 'axes.spines.right': False, 'axes.edgecolor': '#ACBBC5'}
    with plt.rc_context(style):
        fig = plt.figure(figsize=(12, 5.8), facecolor='white')
        fig.text(.048, .903, 'A smaller sideways force comes with an energy error',
                 size=18, weight='bold')
        fig.text(.049, .835, 'Tilted layers with two waves     /     Uniform pressure and density'
                 '     /     Dimensionless, instantaneous measurements', color=muted, size=11)
        left = fig.add_axes([.09, .26, .35, .445])
        right = fig.add_axes([.575, .26, .38, .445])
        for ax in (left, right):
            ax.grid(axis='y', color=grid)
            ax.tick_params(length=2, pad=5)
            ax.set_axisbelow(True)
        left.set_title('False acceleration in undisturbed flow', weight='bold', pad=15)
        left.set_xscale('log', base=2)
        left.set_yscale('log')
        for key, color, style, marker, label in [
                ('matched', orange, '-', 's', 'Matched control'),
                ('R298', gray, '--', '^', 'Earlier formula (R298)'),
                ('split', blue, '-', 'o', 'Separate formulas')]:
            left.plot(n, [r[key]['rms'] for r in rows], label=label, color=color,
                      lw=2., ls=style, marker=marker, ms=7, mec='white')
        ticks = [1e-4, 1e-3, .01, .1, 1.]
        left.set(xlim=(56, 590), ylim=(4e-5, 5.), xticks=n, xticklabels=n,
                 yticks=ticks, yticklabels=[f'{v:g}' for v in ticks],
                 xlabel='Cells per side', ylabel='Acceleration RMS')
        left.minorticks_off()
        ratio = rows[-1]['R298']['rms']/rows[-1]['split']['rms']
        left.text(.07, .12, f'{ratio:.0f}× smaller than R298\nat {n[-1]} cells per side',
                  transform=left.transAxes, color=blue, weight='bold')
        right.set_title(f'Net kinetic power after a small disturbance at {n[-1]}²',
                        weight='bold', pad=15)
        right.axvline(0., color=grid, lw=1)
        right.plot(x*1000, 1000*x*probe['predicted_slope'], color=ink, ls='--',
                   lw=1.8, label='Predicted slope', zorder=2)
        right.plot(x*1000, measured('matched'), color=orange, marker='s', ms=6,
                   mec='white', lw=1.6, zorder=3)
        right.plot(x*1000, measured('split'), color=blue, marker='o', ms=7,
                   mec='white', lw=0, zorder=4)
        right.set(xlim=(-17, 17), ylim=(-1, 1), xticks=[-16, -8, 0, 8, 16],
                  yticks=[-1, -.5, 0, .5, 1], xlabel='Signed disturbance amplitude  (×10⁻³)',
                  ylabel='Rate of change of kinetic energy  (×10⁻³)')
        right.text(-15.5, .72, 'Energy added', weight='bold', color=blue)
        right.text(15.5, -.79, 'Energy removed', ha='right', weight='bold', color=blue)
        handles, labels = left.get_legend_handles_labels()
        line, prediction = right.get_legend_handles_labels()
        fig.legend(handles[::-1]+line, labels[::-1]+prediction, loc='center',
                   bbox_to_anchor=(.5, .064), ncol=4, fontsize=10.5, columnspacing=2.3)
        fig.savefig(output, dpi=150)
        plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.source, args.output)
