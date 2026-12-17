"""R302 mixed-layer comparison from the three archived measurement files."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, ScalarFormatter
import numpy as np


def plot(split: Path, baseline: Path, current: Path, output: Path) -> None:
    reports = [json.loads(path.read_text()) for path in (split, baseline, current)]
    if any(r['stop'] != 'static comparison complete' for r in reports):
        raise ValueError('Incomplete static comparison')
    levels = [r['shear_levels']['mixture'] for r in reports]
    sizes = [row['n'] for row in levels[2]]
    n = sizes[-1]
    ink, muted, grid = '#132E43', '#455F72', '#DEE7EB'
    colors = ['#BE551B', '#647183', '#006D79']
    names = ['R300  Separate force and energy', 'R301  One interval', 'R302  Two intervals']
    style = {'font.size': 10, 'text.color': ink, 'axes.labelcolor': muted,
             'xtick.color': muted, 'ytick.color': muted, 'legend.frameon': False,
             'axes.spines.top': False, 'axes.spines.right': False, 'axes.edgecolor': '#ACBBC5'}
    with plt.rc_context(style):
        fig = plt.figure(figsize=(12, 6.1), facecolor='white')
        fig.text(.046, .902, 'Longer transfers reduce false spin while balancing kinetic energy',
                 size=16.5, weight='bold')
        fig.text(.047, .84, 'Tilted layers with two waves     /     Instantaneous, dimensionless rates'
                 '     /     Both tests have a target of zero', color=muted, size=10.8)
        left = fig.add_axes([.093, .254, .362, .452])
        right = fig.add_axes([.589, .254, .36, .452])
        for ax in (left, right):
            ax.tick_params(length=2, pad=5)
            ax.grid(axis='y', color=grid)
            ax.set_axisbelow(True)
        left.set_title('False vorticity change as the grid is refined', weight='bold', pad=17)
        left.set(xscale='log', yscale='log', xlabel='Cells per side',
                 ylabel='RMS curl of acceleration', ylim=(.002, 80), xlim=(58, 570))
        left.xaxis.set_major_locator(FixedLocator(sizes))
        left.xaxis.set_major_formatter(ScalarFormatter())
        left.minorticks_off()
        right.set_title(f'Net kinetic power on the {n} × {n} grid', weight='bold', pad=17)
        right.axvline(0, color=grid, lw=1)
        right.set(xlabel='Signed disturbance amplitude  (×10⁻³)', ylabel='Net power  (×10⁻³)',
                  xlim=(-17, 17), xticks=[-16, -8, 0, 8, 16], ylim=(-1.05, 1.05),
                  yticks=[-1, -.5, 0, .5, 1])

        for i, report in enumerate(reports):
            waves = [row['split'] if i == 0 else row for row in levels[i]]
            line = dict(color=colors[i], lw=2., marker=['s', 'D', 'o'][i], mec='white',
                         ls=['--', ':', '-'][i], ms=[6, 7, 6][i], label=names[i])
            left.plot([row['n'] for row in levels[i]], [w['curl_rms'] for w in waves], **line)
            probe = next(p for p in report['probes'] if p['direction'] == 1 and p['n'] == n)
            points = [(0., probe['base'])]
            for pair in probe['pairs']:
                points.extend([(-pair['epsilon'], pair['minus']), (pair['epsilon'], pair['plus'])])
            points.sort()
            x = [1000*epsilon for epsilon, _ in points]
            y = [1000*(p['split']['work'] if i == 0 else p['net']) for _, p in points]
            right.plot(x, y, **line)
        fig.legend(*left.get_legend_handles_labels(), loc='center', bbox_to_anchor=(.51, .116),
                   ncol=3, fontsize=10.5, columnspacing=2.6)
        fig.text(.5, .038, 'The left scale is logarithmic. On the right the two momentum rules '
                 'coincide at zero to plotting precision.', ha='center', color=muted, size=10.5)
        fig.savefig(output, dpi=150)
        plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('split', 'baseline', 'current', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    plot(args.split, args.baseline, args.current, args.output)
