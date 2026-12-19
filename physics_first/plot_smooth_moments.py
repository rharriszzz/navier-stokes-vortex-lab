"""R324. Geometry of the water patch and errors relative to the smooth prediction."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np

from .plot_isobar_budget import COLD, MID, WARM, INK, GRAY, LINE


def plot(source: Path, output: Path):
    data = json.loads(source.read_text())
    rows = [r for r in data['rows'] if r['shape'] == 'ellipse']
    h = np.array([r['h']*1000 for r in rows])
    if list(h) != [4, 2, 1, .5]:
        raise ValueError('unexpected grids')
    gap = []
    for r in rows:
        y, p = r['coupled'], r['leading']
        values = np.array([*y['error'], y['torque']])
        leading = np.array([*p['error'], p['torque']])
        if (not np.allclose(values/leading-1, r['relative_gap'][:3], atol=1.e-14, rtol=0)
                or values[2] >= 0 or np.any(values[:2] <= 0) or not np.all(values/leading < 1)):
            raise ValueError('signed comparison')
        gap.append(100*(1-values/leading))
    finest = rows[-1]['coupled']
    u, v = rows[0]['speeds']
    fig = plt.figure(figsize=(13, 7.15), facecolor='white')

    def label(x, y, text, size=11, color=GRAY, weight='normal'):
        fig.text(x, y, text, fontsize=size, color=color, weight=weight)

    label(.045, .916, 'Excess mass moves too fast on the grid', 23, INK, 'bold')
    label(.045, .857, 'At constant pressure the patch should move with the water. '
          'Unequal fractional errors along its two axes produce a clockwise torque.', 12)
    label(.045, .766, 'A steeper gradient across the short axis', 14, INK, 'bold')
    label(.045, .715, f'Uniform flow  ·  {1000*u:g} mm/s right, {1000*v:g} mm/s up')
    ax = fig.add_axes([.085, .293, .35, .38])
    y, x = np.mgrid[-18:18:361j, -30:30:601j]
    z = (x/24)**2+(y/12)**2
    temp = np.full_like(z, 22.)
    temp[z < 1] -= 4*np.exp(-z[z < 1]/(1-z[z < 1]))
    colors = LinearSegmentedColormap.from_list('water', [COLD, '#54a9b4', '#cce5df', '#fff0dc'])
    ax.imshow(temp, extent=(-30, 30, -18, 18), cmap=colors, origin='lower')
    ax.contour(x, y, temp, levels=(19, 20, 21), colors='white', linewidths=.95)
    ax.contour(x, y, z, levels=(1,), colors=GRAY, linewidths=.95, linestyles='dashed')
    ax.text(0, 0, '18 °C', color='white', ha='center', va='center', weight='bold', size=12)
    ax.text(-27.5, 13, '22 °C', color=INK, weight='bold', size=11)
    ax.annotate('', (26, 15), (14, 9), arrowprops=dict(arrowstyle='-|>', lw=2.4,
                                                        color=INK, mutation_scale=16))
    ax.set_xticks([-24, -12, 0, 12, 24])
    ax.set_yticks([-12, 0, 12])
    ax.set_xlabel('Horizontal position (mm)', color=GRAY)
    ax.set_ylabel('Vertical position (mm)', color=GRAY)
    label(.51, .766, 'The smooth prediction improves with resolution', 14, INK, 'bold')
    label(.51, .715, 'First moment errors and torque below predicted magnitudes (%)')
    plot_ax = fig.add_axes([.55, .293, .293, .38])
    plot_ax.set_yscale('log')
    plot_ax.set_ylim(.066, 40)
    plot_ax.set_xlim(-.1, 3.1)
    plot_ax.set_xticks(range(4), [f'{x:g}' for x in h])
    plot_ax.set_yticks([.1, .3, 1, 3, 10, 30], ['0.1', '0.3', '1', '3', '10', '30'])
    plot_ax.minorticks_off()
    plot_ax.set_xlabel('Grid spacing (mm)', color=GRAY)
    plot_ax.grid(axis='y', color=LINE, lw=.75)
    for values, color, name, marker, offset in zip(
            np.transpose(gap), (COLD, MID, WARM), ('Horizontal', 'Vertical', 'Torque'),
            ('o', 's', 'D'), (0, -8, 8)):
        plot_ax.plot(range(4), values, lw=2, color=color, marker=marker,
                     mfc='white', mew=1.8, markersize=6, clip_on=False)
        plot_ax.annotate(f'{name}  {values[-1]:.2f}%', (3, values[-1]), xytext=(15, offset),
                         textcoords='offset points', weight='bold', color=color, va='center')
    for frame in (ax, plot_ax):
        frame.tick_params(colors=GRAY, length=0, pad=6)
        for edge in frame.spines.values():
            edge.set_visible(False)
    fig.add_artist(plt.Line2D([.045, .955], [.18, .18], transform=fig.transFigure, color=LINE))
    label(.045, .108, 'At 0.5 mm', 14, INK, 'bold')
    label(.045, .061, 'Initial errors')
    for x0, title, val, color in zip((.24, .49, .74),
            ('Horizontal speed', 'Vertical speed', 'Torque per unit depth'),
            [*(f'+{a*1e6:.2f} µm/s' for a in finest['speed_error']),
             f"−{abs(finest['torque'])*1e9:.3f} nN"], (COLD, MID, WARM)):
        label(x0, .116, title)
        label(x0, .056, val, 17, color, 'bold')
    fig.savefig(output, dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.source, args.output)
