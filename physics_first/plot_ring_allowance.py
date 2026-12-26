"""R399. Exact changes in disjoint matches and counts on the ten fixed maps."""
import argparse
import csv
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from .plot_ring_flight import LINE
from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_order import RUST


def load(folder, name):
    with (folder/(name+'.csv')).open(newline='') as stream:
        return list(csv.DictReader(stream))


def curve(rows, problem):
    return [(F(r['factor'])*25, int(r['joint_disjoint'])) for r in rows
            if r['case'] == 'all' and r['problem'] == problem]


def staircase(ax, summary, steps):
    ax.set(xlim=(-1, 101), ylim=(-2, 74), xticks=range(0, 101, 25), yticks=range(0, 71, 10))
    ax.spines[:].set_visible(False)
    ax.tick_params(axis='both', length=0, colors=MUTED, labelsize=11.5, pad=7)
    ax.set_xticklabels([f'{k}%' for k in range(0, 101, 25)])
    ax.set_axisbelow(True)
    ax.grid(axis='y', lw=.85, color=LINE)
    for problem, color, marker in [('pairs', TEAL, 'o'), ('original', RUST, 's')]:
        changes = curve(steps, problem)
        points = curve(summary, problem)
        if not all(max(n for x, n in changes if x <= t) == v for t, v in points):
            raise ValueError('event and probe differ')
        changes.append(points[-1])
        x, y = zip(*changes, strict=True)
        ax.step(list(map(float, x)), y, where='post', color=color, lw=2.6,
                ls='-' if problem == 'pairs' else '--')
        for t, v in points[1:]:
            ax.scatter(float(t), v, marker=marker, color=color, s=83, edgecolor='white', zorder=3)
            offset = (0, 9) if problem == 'pairs' else (10 if t == 25 else 0, -17)
            ax.annotate(str(v), (float(t), v), xytext=offset, textcoords='offset points',
                        ha='center', fontsize=12, weight='bold', color=color,
                        bbox=dict(facecolor='white', edgecolor='none', pad=.45))
    ax.set_xlabel('Share of the full numerical allowance', color=MUTED, labelpad=11, fontsize=12)


def by_map(ax, summary):
    sites = {}
    for r in summary:
        if r['case'] != 'all' and r['problem'] == 'pairs':
            sites.setdefault((r['case'], r['width_mm']), []).append(int(r['joint_disjoint']))
    if len(sites) != 10 or any(len(v) != 5 for v in sites.values()):
        raise ValueError('map inventory')
    total = list(map(sum, zip(*sites.values(), strict=True)))
    if total != [v for t, v in curve(summary, 'pairs')]:
        raise ValueError('sum over maps')
    palette = LinearSegmentedColormap.from_list('count', ['#edf4f5', '#87c7be', TEAL])
    ceiling = max(map(max, sites.values()))
    ax.set(xlim=(-.08, 10.9), ylim=(-.5, 11.9))
    ax.set_axis_off()

    def text(x, y, s, color=INK, weight='normal', align='center'):
        ax.text(x, y, s, color=color, weight=weight, ha=align, va='center', size=11.5)

    columns = [4.63 + j*1.37 for j in range(5)]
    text(0, 11.4, 'Map', MUTED, 'bold', 'left')
    text(3.67, 11.4, 'Width, mm', MUTED, 'bold', 'right')
    for x, label in zip(columns, range(0, 101, 25), strict=True):
        text(x, 11.4, f'{label}%', MUTED, 'bold')
    for i, ((site, width), values) in enumerate(sites.items()):
        y = 10.35-i
        if not i or site != prev:
            text(0, y, site.title(), INK, 'bold', 'left')
            ax.axhline(y+.51, color=LINE, lw=.9, zorder=-1)
        prev = site
        text(3.67, y, 'point' if width == '0.0' else width, MUTED, 'normal', 'right')
        for x, n in zip(columns, values, strict=True):
            fill = palette(n/ceiling) if n else '#f4f6f7'
            ax.add_patch(Rectangle((x-.65, y-.44), 1.3, .88, facecolor=fill, edgecolor='none'))
            text(x, y, str(n), 'white' if n/ceiling > .72 else INK if n else MUTED,
                 'bold' if n else 'normal')
    ax.axhline(.8, color=LINE, lw=1)
    text(0, .14, 'Sum', INK, 'bold', 'left')
    for x, n in zip(columns, total, strict=True):
        text(x, .14, str(n), TEAL, 'bold')


def plot(folder, dest):
    summary = load(folder, 'summary')
    steps = load(folder, 'steps')
    fig = plt.figure(figsize=(16.6, 9.3))

    def text(x, y, s, size=12, color=INK, bold=False):
        fig.text(x, y, s, ha='left', va='center', size=size, color=color,
                 weight='bold' if bold else 'normal')

    def line(x, y, u, v, **options):
        fig.add_artist(Line2D([x,u], [y,v], transform=fig.transFigure, **options))

    text(.038, .94, 'Half the numerical allowance still permits 44 disjoint matches', 21, bold=True)
    text(.038, .883, 'A match gives the same two signed circulation changes for opposite verdicts on slowing. '
         'Disjoint matches use each record only once.', 12.8, MUTED)
    line(.038, .835, .962, .835, lw=1, color=LINE)
    text(.038, .783, 'Maximum disjoint matches across ten maps', 15.4, bold=True)
    for x, color, name, marker in [(.041, TEAL, 'Two tracings', 'o'), (.244, RUST, 'Known original', 's')]:
        line(x, .722, x+.036, .722, color=color, lw=2.5, ls='-' if marker=='o' else '--')
        line(x+.018, .722, x+.018, .722, color=color, marker=marker, ms=7)
        text(x+.048, .722, name, 12, color, True)
    staircase(fig.add_axes([.066, .274, .378, .39]), summary, steps)
    line(.49, .19, .49, .79, lw=1, color=LINE)
    text(.524, .783, 'Two tracings on the same map', 15.4, bold=True)
    text(.524, .722, 'Each cell gives the maximum with one set of values on that map.', 11.8, MUTED)
    by_map(fig.add_axes([.524, .183, .438, .495]), summary)
    line(.038, .16, .962, .16, lw=1, color=LINE)
    text(.038, .112, 'At half the allowance all 44 disjoint matches come from the three Narrow maps. '
         'Only the Wide maps add to the count in the final quarter.', 11.6, bold=True)
    text(.038, .06, 'Percentages scale the numerical bounds on each term. The two comparisons use different groups. '
         'Neither curve gives an experimental error rate.', 11.4, MUTED)
    fig.savefig(dest, dpi=132, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder', type=Path)
    cli.add_argument('destination', type=Path)
    options = cli.parse_args()
    plot(options.folder, options.destination)
