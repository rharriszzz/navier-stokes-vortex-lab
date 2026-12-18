"""R316. Paired comparisons at +0.08 m/s from the signed water archive."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

INK, GRAY, GRID = '#102f42', '#435d70', '#d9e4ea'
BLUE, TEAL, RUST = '#486686', '#00796d', '#b4461d'


def vertical_profile(core, fields, row):
    """Read the vertical component along x = 0 at zero tilt, in mm and mm/s²."""
    prefix = 'h1_a0_'
    h = 1000*row['h_m']
    half = round(35/h)
    side = 2*half
    j, i = core[prefix+'j'], core[prefix+'i']
    used = np.zeros((side, side+1), bool)
    used[j, i] = used[j, i+1] = True
    y, x = np.nonzero(used)
    axis = x == half
    result = {}
    for k in ('plus_R302', 'plus_corrected', 'prediction'):
        result[k] = 1000*fields[prefix+k][-len(y):][axis]
    if not np.isclose(result['plus_corrected'].max(),
                      row['faces']['norms']['corrected']['max_abs']*1000):
        raise ValueError('profile misses the peak')
    return (y[axis]-half+.5)*h, result


def plot(directory, core, output):
    data = json.loads((directory/'controls.json').read_text())
    rows = [r for r in data['pooled'] if r['frame'] == 'plus']
    with np.load(core) as squares, np.load(directory/'errors.npz') as fields:
        y, profile = vertical_profile(squares, fields, rows[1])

    fig = plt.figure(figsize=(13.5, 6.55))
    fig.text(.045, .91, 'Fewer wrong circulation signs, a larger peak acceleration error',
             color=INK, weight='bold', size=20)
    fig.text(.045, .844, 'A water vortex moving at +0.08 m/s   •   One instant at uniform pressure and density',
             color=GRAY, size=12)
    left = fig.add_axes([.073, .233, .36, .424])
    right = fig.add_axes([.562, .233, .393, .424])
    for ax, title, label in (
        (left, 'Patches with the wrong sign', 'Reconstructed circulation change, four tilts'),
        (right, 'Vertical acceleration error (mm/s²)', 'Transport at x = 0, tilt 0°, spacing 0.3125 mm'),
    ):
        ax.text(0, 1.25, title, color=INK, weight='bold', size=14, transform=ax.transAxes)
        ax.text(0, 1.125, label, color=GRAY, size=11, transform=ax.transAxes)
        ax.tick_params(length=0, pad=7, labelsize=10.5, colors=INK)
        ax.set_axisbelow(True)
        ax.grid(axis='y', color=GRID, lw=.9)
        for spine in ax.spines.values():
            spine.set_visible(False)

    groups = np.arange(3)
    counts = [r['reconstructed']['signs'] for r in rows]
    for offset, method, color, title in ((-.17, 'R302', BLUE, 'Two intervals'),
                                         (.17, 'corrected', TEAL, 'Corrected')):
        values = [r[method]['wrong'] for r in counts]
        bars = left.bar(groups+offset, values, width=.31, color=color, label=title)
        left.bar_label(bars, size=12, color=color, weight='bold', padding=3)
    left.set(ylim=(0, 30), xticks=groups, yticks=[0, 10, 20, 30],
             xticklabels=[f"{r['h_m']*1000:g} mm\n{c['corrected']['total']:,} patches"
                          for r, c in zip(rows, counts)])
    left.legend(loc='upper right', frameon=False, fontsize=10.5, labelcolor=INK)
    right.axhline(0, color=GRAY, lw=1)
    right.plot(y, profile['plus_R302'], color=BLUE, lw=2.5, label='Two intervals')
    right.plot(y, profile['plus_corrected'], color=TEAL, lw=3, label='Corrected')
    right.plot(y, profile['prediction'], 'o', mfc='white', mec=RUST, mew=1.4, ms=4.6,
               label='Predicted gradient')
    right.set(ylim=(-1.67, 1.67), xlim=(-4.5, 4.5), xticks=[-4, -2, 0, 2, 4],
              yticks=[-1.5, -1, -.5, 0, .5, 1, 1.5])
    right.set_xlabel('Vertical position (mm)', size=10.5, color=INK, labelpad=7)
    right.legend(loc='upper right', fontsize=10, framealpha=1, edgecolor='white', labelcolor=INK)
    pair = rows[1]['reconstructed']['replacement']['R302']
    fig.text(.048, .054, f"At 0.3125 mm the correction fixes {pair['corrected']} signs and introduces "
             f"{pair['introduced']} errors.", size=11, color=INK)
    norms = rows[1]['faces']['norms']
    rms = 1-norms['corrected_full']['rms']/norms['R302_full']['rms']
    peak = norms['corrected_full']['max_abs']/norms['R302_full']['max_abs']-1
    fig.text(.532, .054, f'At the same spacing RMS acceleration error falls {rms:.0%} and peak error rises {peak:.0%}.',
             size=10.8, color=INK)
    fig.savefig(output, dpi=140, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('core', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.output.exists():
        parser.error('output exists')
    plot(args.directory, args.core, args.output)
