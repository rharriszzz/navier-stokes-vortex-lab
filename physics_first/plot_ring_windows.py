"""Placement-dependent error for point and square-averaged readings at 7 mm."""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt

from .plot_ring_map import INK, MUTED, TEAL, GOLD


def plot(folder: Path, destination: Path):
    with (folder/'comparison.csv').open() as stream:
        rows = [r for r in csv.DictReader(stream) if r['release'] == 'gap_low']
    with (folder/'effects.csv').open() as stream:
        miss, = [r for r in csv.DictReader(stream) if r['decision'] == 'fail']
    fig = plt.figure(figsize=(11.8, 6.65))

    def label(x, y, s, size=11, color=INK, bold=False, ha='left'):
        fig.text(x, y, s, fontsize=size, color=color, ha=ha, va='center',
                 weight='bold' if bold else 'normal')

    label(.045, .928, 'A half-cell shift pushes one reading past the target', 19., bold=True)
    label(.045, .848, 'At the 7 mm gap, keep the grid spacing at 0.5 mm. Change only the area '
          'of each velocity reading and the grid position.', 11., MUTED)
    label(.045, .747, 'Error at the four grid positions', 13., bold=True)
    label(.625, .747, 'The miss at a vertical shift', 13., bold=True)
    ax = fig.add_axes([.149, .267, .408, .419])
    ax.axvspan(.89, 1., color='#e7f3ef')
    ax.axvline(1., color=GOLD, ls='--', lw=1.5)
    for i, (x, z) in enumerate(((0, 0), (0, .5), (.5, 0), (.5, .5))):
        pair = [r for r in rows if float(r['phase_x']) == x and float(r['phase_z']) == z
                and float(r['width_mm']) in (0., .5)]
        pair.sort(key=lambda r: float(r['width_mm']))
        y = 3-i
        ax.plot([float(r['pct']) for r in pair], [y, y], color='#99b2bb', lw=2, zorder=1)
        for r, color, mark in zip(pair, (INK, TEAL), ('o', 's'), strict=True):
            color = GOLD if r['decision'] == 'fail' else color
            ax.errorbar(float(r['pct']), y, xerr=float(r['error_pct']), capsize=7, color=color,
                        fmt=mark, markersize=5.5, zorder=2)
    ax.set(xlim=(.89, 1.036), ylim=(-.51, 3.51), yticks=range(4),
           yticklabels=['Both axes', 'Horizontal', 'Vertical', 'No shift'],
           xticks=[.90, .94, .98, 1., 1.03], xticklabels=['0.90%', '0.94%', '0.98%', '1%', '1.03%'])
    ax.spines[:].set_visible(False)
    ax.tick_params(colors=INK, length=0, pad=9, labelsize=10.7)
    ax.set_xlabel('Overestimate of slowing', color=INK, labelpad=9, fontsize=11.3)
    for i, (key, text) in enumerate((('bias', 'Perfect map'), ('grid', 'Grid change'),
                                     ('averaging', 'Averaging change'), ('interaction', 'Interaction'))):
        y = .645-.079*i
        label(.625, y, text, 11.7)
        value = f'{float(miss[key]):+.5f}'.replace('-', '−')
        label(.938, y, value, 11.7, INK, False, 'right')
    fig.add_artist(plt.Line2D([.625, .94], [.359, .359], color='#a5bcbf'))
    label(.625, .309, 'Total error', 12.2, GOLD, True)
    label(.938, .309, f"{float(miss['combined']):+.5f}%", 12.2, GOLD, True, 'right')
    label(.625, .227, 'Changes are in percentage points.', 10.5, MUTED)
    label(.625, .18, 'The interaction sign is unresolved.', 10.5, MUTED)
    label(.045, .103, 'Circles show point readings. Squares show averages over a 0.5 mm square. '
          'Whiskers show numerical sensitivity.', 10.9)
    label(.045, .050, 'Each shift is half a cell along the named axis. Only the brown square lies '
          'outside the shaded target range.', 10.8, MUTED)
    fig.savefig(destination, dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
