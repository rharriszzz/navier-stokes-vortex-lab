"""Compare two ways the same Wide drawings land on a square grid of marks."""
import argparse
from fractions import Fraction as F
from math import sqrt
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from .plot_ring_flight import BLUE, LINE
from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_order import RUST
from .plot_ring_remainder import read


def inputs(folder: Path):
    """Check the two illustrated examples against the archived patterns."""
    axes = {r['axis']: (int(r['negative']), int(r['positive'])) for r in read(folder, 'axes')}
    bands = {(axes[r['x_axis']], axes[r['z_axis']]): r for r in read(folder, 'bands')}
    geometry, = [r for r in read(folder, 'geometry') if r['geometry'] == '1216']
    if [geometry[k] for k in ('first_a', 'second_a', 'second_b', 'first_b', 'order', 'inf_um')] != [
            '13', '17', '23', '12', 'both', '1']:
        raise ValueError('unexpected Wide geometry')
    wide = read(folder, 'wide')
    if len(wide) != 27 or any(F(r['gap_um']) <= 0 for r in wide):
        raise ValueError('missing Wide phase or gap')
    for d, x, z in [(F(3, 4), F(1, 5), F(1, 5)), (F(5, 4), F(1, 2), F(0))]:
        def save(s, phi):
            return phi+d*((s-phi+d/2)//d)

        def gaps(phi):
            return tuple(int((save(a, phi)-save(a-1, phi))/d) for a in (0, 1))

        band = bands[gaps(x), gaps(z)]
        if not (F(band['lo']) < d and (not band['hi'] or d < F(band['hi']))):
            raise ValueError('missing joint interval')
        if (band['band'] in geometry['first_bands'].split()) != (d > 1):
            raise ValueError('unexpected first-match pattern')
        points = [(float(save(a, x)), float(save(b, z))) for a, b in ((0, 1), (1, 0), (0, -1))]
        up, right, down = [(a+sqrt(3)*b)/2 for a, b in points]
        pair = (down-right, right-up)
        if d < 1:
            row, = [r for r in wide if r['band'] == band['band'] and r['width_mm'] == '0.0']
            if max(abs(v-float(row[k])) for v, k in
                   zip(pair, ('facing_a_um', 'facing_b_um'), strict=True)) > 1.e-9:
                raise ValueError('wrong illustration')
        elif abs(pair[0]-pair[1]) > 1.e-12:
            raise ValueError('expected equal readings')
        yield float(d), float(x), float(z), points, pair


def panel(ax, d, x, z, saved):
    ax.set(xlim=(-1.54, 1.75), ylim=(-1.64, 1.56), aspect='equal')
    ax.spines[:].set_visible(False)
    ax.set_facecolor('#f6f9fb')
    ax.set_xticks([-1, 0, 1])
    ax.set_yticks([-1, 0, 1])
    ax.tick_params(length=0, pad=6, labelsize=10.3, colors=MUTED)
    for n in range(-3, 4):
        ax.axvline(x+n*d, lw=1, color=LINE)
        ax.axhline(z+n*d, lw=1, color=LINE)
    ax.set_xlabel('Horizontal displacement (µm)', size=11.2, color=MUTED)
    ax.set_ylabel('Vertical displacement (µm)', size=11.2, color=MUTED)
    for (a, b, label), (u, v) in zip([(0, 1, 'Up'), (1, 0, 'Right'), (0, -1, 'Down')], saved, strict=True):
        ax.plot([a, u], [b, v], lw=1.5, color=BLUE, ls=(0, (2, 2)), zorder=2)
        ax.plot(a, b, 'o', ms=7.5, mfc='white', mec=BLUE, mew=1.7, zorder=4)
        ax.plot(u, v, 's', ms=8.5, mfc=INK, mec='white', mew=1.3, zorder=5)
        ha = 'left' if a else 'right'
        ax.annotate(label, (a, b), xytext=(8 if a else -9, 0), textcoords='offset points',
                    color=BLUE, weight='bold', ha=ha, va='center', fontsize=11.6)
    top, right, bottom = saved
    for start, end, color in [(right, bottom, RUST), (top, right, TEAL)]:
        ax.annotate('', xy=end, xytext=start, arrowprops=dict(arrowstyle='-|>', mutation_scale=19,
                    shrinkA=5, shrinkB=5, color=color, lw=3.1), zorder=3)
    ax.annotate('', xy=(-.84, .38), xytext=(-1.28, .38-.44*sqrt(3)),
                arrowprops=dict(arrowstyle='-|>', color=MUTED, lw=1.6, mutation_scale=14))
    ax.text(-.88, .49, 'Flight', size=11, ha='center', color=MUTED)


def plot(folder: Path, destination: Path):
    fig = plt.figure(figsize=(14.4, 9.4))

    def text(x, y, s, size=12, color=INK, bold=False, ha='left'):
        fig.text(x, y, s, size=size, color=color, ha=ha, va='center',
                 weight='bold' if bold else 'normal')

    def rule(x, y, u, v):
        fig.add_artist(Line2D([x, u], [y, v], transform=fig.transFigure, lw=1, color=LINE))

    text(.042, .946, 'When two pairs of tracings give the same movement along flight', 21, bold=True)
    text(.042, .89, 'On the facing side of the Wide map, save each displacement at the nearest grid point. '
         'Then read each arrow along the flight direction.', 12.4, MUTED)
    for x, symbol, edge, fill, label in [(.05, 'o', BLUE, 'white', 'Actual displacement'),
                                         (.267, 's', INK, INK, 'Saved displacement')]:
        fig.add_artist(Line2D([x], [.834], marker=symbol, mec=edge, mfc=fill, mew=1.6, ms=7.8,
                              transform=fig.transFigure))
        text(x+.016, .834, label, 11.6, edge)
    text(.516, .834, '13 → 17     Right to down', 11.8, RUST, True)
    text(.756, .834, '23 → 12     Up to right', 11.8, TEAL, True)
    rule(.042, .794, .96, .794)
    rule(.50, .14, .50, .766)
    for index, (d, x, z, saved, pair) in enumerate(inputs(folder)):
        center = .271 + index*.458
        headline = 'No offset can hide the difference' if not index else 'Both saved arrows point straight down'
        text(center, .749, headline, 14, INK, True, 'center')
        label = f'{d:.2f} µm steps,  horizontal offset {x:.2f} µm,  vertical offset {z:.2f} µm'
        text(center, .705, label, 11.3, MUTED, ha='center')
        panel(fig.add_axes([center-.172, .279, .344, .393]), d, x, z, saved)
        for dx, name, value, color in zip((-.101, .101), ('13 → 17', '23 → 12'), pair, (RUST, TEAL), strict=True):
            text(center+dx, .156, f'{name}    −{abs(value):.3f} µm', 12.2, color, True, 'center')
    rule(.042, .11, .96, .11)
    text(.042, .059, 'The far side moves alike in both pairs. These displacements compare tracings of one image. '
         'The water has not advanced in time.', 11.8, MUTED)
    fig.savefig(destination, dpi=128, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
