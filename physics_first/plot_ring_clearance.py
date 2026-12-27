"""How the smallest gap changes at half a micrometre between marks."""
import argparse
from fractions import Fraction as F
from math import sqrt
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from .plot_ring_flight import LINE
from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_order import RUST
from .plot_ring_remainder import read


def profile(folder, name):
    rows = [r for r in read(folder, 'profile') if r['case'] == 'all' and
            r['measurement'] == 'combined' and r['problem'] == name and F(r['lo']) >= F(1, 4)]
    lines, points = [], {}
    for r in rows:
        x, z, den = (int(r['rate_'+s]) for s in ('x', 'z', 'den'))
        v = (x + sqrt(3)*z)/den
        a, b, d = (float(F(r[k])) for k in ('lo', 'hi', 'delta'))
        if abs(v*d-float(r['gap_um'])) > 1.e-9:
            raise ValueError('inconsistent plotted movement')
        if a == b:
            points[a] = a*v
        elif lines and lines[-1][1:] == (a, v) and points[a] == a*v:
            lines[-1] = lines[-1][0], b, v
        else:
            lines.append((a, b, v))
    if [a for a, b, v in lines] != [.25, 1/3, .5] or lines[-1][1] != 1:
        raise ValueError('unexpected break points')
    return lines, points


def closest(ax, folder):
    ax.set(xlim=(.225, 1.025), ylim=(0, .98))
    ax.spines[:].set_visible(False)
    ax.set_xticks([.25, 1/3, .5, .625, .75, .875, 1], ['¼', '⅓', '½', '⅝', '¾', '⅞', '1'])
    ax.set_yticks([0, .2, .4, .6, .8])
    ax.tick_params(length=0, pad=7, labelsize=11.4, colors=MUTED)
    ax.set_xlabel('Distance between image marks (µm)', size=12, labelpad=11, color=MUTED)
    ax.set_ylabel('Closest gap in movement (µm)', size=12, labelpad=11, color=MUTED)
    ax.grid(axis='y', color=LINE)
    for x in (.25, 1/3, .5, 1):
        ax.axvline(x, color=LINE, linestyle='--', zorder=1)
    for name, color in [('original', TEAL), ('pairs', RUST)]:
        lines, points = profile(folder, name)
        for a, b, v in lines:
            ax.plot([a, b], [a*v, b*v], lw=3.0, color=color)
            for u in (a, b):
                if points[u] != u*v:
                    ax.plot(u, u*v, 'o', ms=7.3, mfc='white', mec=color, mew=1.8, zorder=4)
    for x in (.25, 1/3, .5, 1):
        ax.plot(x, points[x], 'o', ms=8.4, mfc=INK, mec='white', mew=1.2, zorder=5)
    ax.text(.525, .866, '0.8660 at exactly ½ µm', color=INK, weight='bold', va='center', size=11.4)
    ax.text(.703, .70, 'Known original', rotation=26, rotation_mode='anchor',
            color=TEAL, weight='bold', size=12)
    ax.text(.715, .163, 'Pairs of drawings', color=RUST, weight='bold', size=12)
    ax.annotate('Approaches 0.0670', xy=(.498, .067), xytext=(.266, .245), ha='left', color=RUST,
                size=11.6, weight='bold', arrowprops=dict(arrowstyle='->', color=RUST, lw=1.35))


def phase_example(ax, folder):
    row, = [r for r in read(folder, 'wide') if r['number'] == '22246' and r['setting'] == 'infimum']
    pattern, = [r for r in read(folder, 'bands') if r['band'] == row['band']]
    d = F(501, 1000)
    if not F(pattern['lo']) < d < F(pattern['hi']):
        raise ValueError('missing example interval')
    ax.spines[:].set_visible(False)
    ax.set(xlim=(.2479, .2531), ylim=(-.55, 1.75))
    ax.set_yticks([])
    ticks = [.2485, .2505, .2525]
    ax.set_xticks(ticks, [f'{t:.4f}' for t in ticks])
    ax.tick_params(length=0, pad=6, labelsize=10.8, colors=MUTED)
    for x in ticks:
        ax.axvline(x, color=LINE, ls='--')
    for p, y, label in (('x', 1, 'Horizontal offset'), ('z', 0, 'Vertical offset')):
        a, b = (int(pattern[p+'_'+k]) for k in ('minus', 'plus'))
        residuals = (a*d-1, 0, 1-b*d)
        lo, hi = max(residuals)-d/2, min(residuals)+d/2
        if hi-lo != F(1, 500):
            raise ValueError('unexpected offset window')
        x, u = float(lo % d), float(hi % d)
        ax.plot([x, u], [y, y], color=RUST, lw=3.2)
        for t, fill in ((x, 'white'), (u, RUST)):
            ax.plot(t, y, 'o', color=RUST, mfc=fill, ms=8.8, mew=1.7)
        ax.text((x+u)/2, y+.34, label, color=INK, weight='bold', size=10.8, ha='center')
    ax.set_xlabel('Offset of first mark at or above zero (µm)', size=11.2, color=MUTED, labelpad=9)
    x, z, u, v = (int(q) for q in row['steps_a'].split())
    i, j, k, l = (int(q) for q in row['steps_b'].split())
    if (u, v) != (k, l):
        raise ValueError('expected the same far movement')
    return tuple(float(d)*(a+sqrt(3)*b)/2 for a, b in [(x, z), (i, j)])


def plot(folder: Path, destination: Path):
    fig = plt.figure(figsize=(14.5, 8.15))

    def text(x, y, s, size=12, color=INK, bold=False, ha='left'):
        fig.text(x, y, s, size=size, color=color, ha=ha, va='center',
                 weight='bold' if bold else 'normal')

    def rule(x, y, u, v):
        fig.add_artist(Line2D([x, u], [y, v], transform=fig.transFigure, lw=1, color=LINE))

    text(.04, .939, 'How much separates two readings of the same image?', 21, bold=True)
    text(.04, .877, 'Compare drawings that lead to different decisions about slowing. '
         'Require both signed circulation changes to agree within their numerical ranges.', 11.8, MUTED)
    text(.04, .806, 'Pairs of drawings', 12, RUST, True)
    text(.234, .806, 'Known original', 12, TEAL, True)
    for x, fill, label in ((.445, INK, 'Included endpoint'), (.67, 'white', 'Limit only')):
        fig.add_artist(Line2D([x], [.806], marker='o', mfc=fill, mec=INK, mew=1.6, ms=7,
                              transform=fig.transFigure))
        text(x+.015, .806, label, 11.6)
    rule(.04, .764, .96, .764)
    rule(.608, .137, .608, .73)
    closest(fig.add_axes([.098, .246, .49, .474]), folder)
    text(.635, .701, 'Wide at 0.501 µm between marks', 13.4, bold=True)
    text(.635, .641, 'Each offset must fall inside a 0.002 µm range', 11.1, MUTED)
    text(.635, .605, 'to give the closest pair of readings.', 11.1, MUTED)
    a, b = phase_example(fig.add_axes([.635, .356, .324, .228]), folder)
    text(.635, .210, f'13 → 17     {a:.4f} µm       23 → 12     {b:.4f} µm'.replace('-', '−'), 11.4, INK, True)
    text(.635, .155, f'Facing gap {abs(a-b):.4f} µm     ·     Far gap zero', 11.8, RUST, True)
    rule(.04, .112, .96, .112)
    text(.04, .057, 'Use the larger gap on the facing and far sides. '
         'The curves show the smallest such gap across ten maps and all shared offsets.', 11.8, MUTED)
    fig.savefig(destination, dpi=128, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
