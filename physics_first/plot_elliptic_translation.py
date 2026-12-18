"""Plot a single R308 patch and its neighbors across three frames."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch, Rectangle
import numpy as np

from .plot_elliptic_circulation import INK, MUTED, GRID, GROWTH, DECAY


def plot(source: Path, baseline: Path, output: Path) -> None:
    report = json.loads((source/'controls.json').read_text())
    prior = json.loads((baseline/'controls.json').read_text())
    if any(r['stop'] != 'static comparison complete' for r in (report, prior)):
        raise ValueError('incomplete comparison')
    h = .0003125
    method = 'R302'
    pooled = next(row for row in report['pooled'] if row['h_m'] == h and row['method'] == method)
    example = pooled['plus']['worst_new']
    angle = example['angle_deg']

    def case(r):
        return next(row for row in r['cases'] if row['h_m'] == h and row['method'] == method
                    and row['angle_deg'] == angle)

    row, zero = case(report), case(prior)
    p = row['prefix']
    with np.load(baseline/'core.npz') as old, np.load(source/'translation.npz') as new:
        i, j = old[p+'i'], old[p+'j']
        gamma, outward = old[p+'gamma'], old[p+'outward']
        exact = old[p+'diffusion']/gamma
        rates = {'zero': (old[p+method]+outward+old[p+'stress'])/gamma}
        for name, sign in [('minus', -1), ('plus', 1)]:
            rates[name] = (new[p+name+'_'+method]+outward+sign*new[p+'edge']
                           + new[p+name+'_stress'])/gamma
    x, y = example['x_mm'], example['y_mm']
    k, = np.flatnonzero(np.isclose((i+.5)*h*1000-35, x) & np.isclose((j+.5)*h*1000-35, y))
    if not np.isclose(rates['plus'][k], example['moving'], rtol=0., atol=1e-12):
        raise ValueError('example differs from archive')

    fig = plt.figure(figsize=(12.2, 7.4), facecolor='white')
    fig.text(.056, .918, 'Travel across the grid can reverse a patch’s apparent growth',
             color=INK, size=20, weight='bold')
    fig.text(.056, .86, f'Tilt {angle:g}°    /    Two intervals of momentum transfer    /    '
             f'{len(i):,} squares, each 0.3125 mm wide', color=MUTED, size=12)
    labels = [(GRID, 'Correct sign'), (GROWTH, 'False growth'), (DECAY, 'False decay')]
    palette = ListedColormap([c for c, _ in labels])
    fig.legend(handles=[Patch(color=c, label=t) for c, t in labels], loc='upper left',
               bbox_to_anchor=(.047, .85), ncol=3, frameon=False, fontsize=11, labelcolor=INK)
    frames = [('minus', '−0.08 m/s'), ('zero', '0 m/s'), ('plus', '+0.08 m/s')]
    for col, (name, title) in enumerate(frames):
        ax = fig.add_axes([.058+col*.32, .434, .285, .294])
        m = rates[name]
        if min(abs(exact).min(), abs(m).min()) <= report['sign_limit_per_s']:
            raise ValueError('unresolved sign in selected map')
        growth, decay = (exact < 0) & (m > 0), (exact > 0) & (m < 0)
        counts = (zero if name == 'zero' else row[name])['counts']
        if (growth.sum(), decay.sum()) != (counts['false_growth'], counts['false_decay']):
            raise ValueError('map differs from sign counts')
        side = round(.07/h)
        pixels = np.full((side, side), np.nan)
        pixels[j, i] = growth+2*decay
        ax.imshow(pixels, origin='lower', extent=(-35, 35, -35, 35), cmap=palette,
                  vmin=0, vmax=2, interpolation='nearest')
        ax.add_patch(Rectangle((x-h*500, y-h*500), h*1000, h*1000, ec=INK, lw=1, fill=False))
        ax.annotate('', (x+.13, y+.13), (x+1.32, y+1.95),
                    arrowprops=dict(arrowstyle='-|>', color=INK, lw=1.6, mutation_scale=13))
        ax.set(xlim=(-9, 9), ylim=(-5.6, 5.6), xticks=[-8, -4, 0, 4, 8], yticks=[-4, 0, 4])
        ax.set_title(title, loc='left', color=INK, fontsize=12, weight='bold', pad=9)
        ax.set_title(f'{counts["wrong"]} wrong', loc='right', color=MUTED, fontsize=11, pad=9)
        ax.spines[['top', 'right']].set_visible(False)
        ax.spines[['bottom', 'left']].set_color('#B4C5CE')
        ax.set_xlabel('x (mm)', color=MUTED)
        if not col:
            ax.set_ylabel('y (mm)', color=MUTED)
        ax.tick_params(colors=MUTED, labelsize=9, length=3)

    fig.text(.056, .30, 'Fractional circulation change in the marked square (s⁻¹)',
             color=INK, size=13, weight='bold')
    ax = fig.add_axes([.151, .093, .784, .166])
    ax.set(xlim=(-.012, .076), ylim=(-.5, 2.6), xticks=[0, .02, .04, .06],
           yticks=[2, 1, 0], yticklabels=[t for _, t in frames])
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, colors=MUTED, labelsize=10)
    ax.grid(axis='x', color=GRID, zorder=0)
    ax.axvline(0, color=MUTED, lw=1)
    ax.axvline(exact[k], color='#228061', lw=2, ls='--')
    ax.text(exact[k], 2.82, f'True rate  {exact[k]:+.5f}', ha='center', color='#187153',
            size=11, weight='bold')
    for r, (name, _) in enumerate(frames):
        rate = rates[name][k]
        color = INK if rate*exact[k] > 0 else DECAY
        ax.hlines(2-r, 0, rate, lw=4, color=color)
        ax.plot(rate, 2-r, 'o', color=color, ms=9)
        ax.text(max(0, rate)+.0016, 2-r, f'{rate:+.5f}', va='center', color=color,
                size=11, weight='bold')
    fig.savefig(output, dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('baseline', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.source, args.baseline, args.output)
