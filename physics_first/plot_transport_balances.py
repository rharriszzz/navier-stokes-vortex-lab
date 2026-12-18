"""R313. Signed torque and power at fixed resolutions from the saved budgets."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

INK, GRAY, GRID = '#142f44', '#445f70', '#dbe4e9'
BLUE, ORANGE, TEAL = '#246194', '#b04120', '#087565'


def panel(ax, title, subtitle, labels, values, colors, limits, ticks, unit):
    ax.text(0, 1.18, title, size=15, weight='bold', color=INK, transform=ax.transAxes)
    ax.text(0, 1.08, subtitle, size=11, color=GRAY, transform=ax.transAxes)
    y = np.array([3.6, 2.6, 1., 0.])
    ax.set(xlim=limits, ylim=(-.55, 4.15), yticks=y, yticklabels=labels, xticks=ticks)
    ax.tick_params(length=0, labelsize=10.5, pad=7, colors=INK)
    ax.grid(axis='x', lw=.8, color=GRID)
    ax.set_axisbelow(True)
    ax.axvline(0, color=INK, lw=1.1)
    ax.axhline(1.8, color=GRID, lw=1)
    ax.barh(y, values, color=colors, height=.56)
    for pos, value in zip(y, values):
        direction = np.sign(value)
        ax.annotate(f'{value:+.2f}'.replace('-', '−'), xy=(value, pos), xytext=(direction*6, 0),
                    textcoords='offset points', va='center', ha='left' if value > 0 else 'right',
                    size=11, weight='bold', color=INK)
    ax.set_xlabel(unit, labelpad=10, size=11, color=INK)
    for spine in ax.spines.values():
        spine.set_visible(False)


def plot(report, path):
    if report['stop'] != 'static comparison complete':
        raise ValueError('incomplete comparison')
    ellipse = next(t['stored'] for t in report['ellipse']
                   if t['angle_deg'] == 22.5 and t['h_m'] == .0003125)
    waves = [next(t['stored'] for t in report['periodic'] if t['n'] == 64 and t['case'] == k)
             for k in ('triad', 'reverse')]
    torque = [ellipse[k][3]*1e9 for k in ('curvature', 'covariance', 'R302', 'R302_grid')]
    work = [case[key][2]*1e5 for case in waves for key in ('sample', 'R302_error')]
    fig = plt.figure(figsize=(13.8, 5.65))
    fig.text(.034, .91, 'A grid can conserve kinetic energy and still turn the vortex',
             weight='bold', size=21, color=INK)
    fig.text(.034, .845, 'Two intervals of momentum transfer  /  instantaneous rates  /  uniform density',
             size=12, color=GRAY)
    panel(fig.add_axes([.133, .235, .333, .42]), 'Water vortex', 'Tilt +22.5°   ·   spacing 0.3125 mm',
          ['Curvature', 'Covariance', 'Leading sum', 'Grid torque'], torque, [ORANGE, BLUE, GRAY, INK],
          (-68, 46), [-60, -40, -20, 0, 20, 40], 'Torque per depth (nN)    ·    positive adds spin')
    panel(fig.add_axes([.648, .235, .324, .42]), 'Three interacting waves', 'Periodic 64² grid   ·   lower pair reverses velocity',
          ['Exact face rates', 'Force error', 'Exact face rates', 'Force error'], work,
          [TEAL, GRAY, TEAL, GRAY], (-4.7, 4.7), [-4, -2, 0, 2, 4],
          'Mean power (10⁻⁵, dimensionless)    ·    positive adds energy')
    fig.text(.034, .049, 'Curvature alone gives twice the leading torque.', size=12, color=INK)
    fig.text(.533, .049, 'In both directions the two powers sum to zero within roundoff.',
             size=12, color=INK)
    fig.savefig(path, dpi=145, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(json.loads((args.directory/'controls.json').read_text()), args.output)
