"""Signed one-axis errors and full enclosures for the half-millimetre grid."""
import argparse
import csv
import math
from pathlib import Path

import matplotlib.pyplot as plt

from .plot_ring_map import INK, MUTED, TEAL, GOLD


def read(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def plot(folder: Path, destination: Path):
    rows = read(folder/'comparison.csv')
    sectors = read(folder/'sectors.csv')
    upstream = Path(__file__).resolve().parents[1]/'docs/physics-first/r357'
    refs = {r['release']: 100*float(r['factor'])/float(r['effect'])
            for r in read(upstream/'comparison.csv')}
    if len(rows) != 3 or len(sectors) != 768 or any(r['decision'] != 'sufficient' for r in rows):
        raise ValueError('unexpected offset inventory')
    fig = plt.figure(figsize=(11.7, 6.45))

    def label(x, y, s, size=11, color=INK, bold=False, ha='left'):
        fig.text(x, y, s, fontsize=size, color=color, weight='bold' if bold else 'normal',
                 ha=ha, va='center')

    label(.045, .928, 'The cubic grid stays within 1% at every translation', 19, bold=True)
    label(.045, .856, 'The two directions bias the reading in opposite ways. Each position of the '
          '0.5 mm grid applies to both sides of the ring.', 11.1, MUTED)
    label(.045, .763, 'Change from sampling along one axis', 13, bold=True)
    label(.55, .763, 'Total error across all grid positions', 13, bold=True)
    label(.045, .704, 'Horizontal shift', 10.9, GOLD, True)
    label(.205, .704, 'Vertical shift', 10.9, TEAL, True)
    label(.55, .704, 'The shaded area is the target range.', 10.9, MUTED)
    right = fig.add_axes([.555, .257, .405, .392])
    right.axvspan(-1, 1, color='#e4f2ee')
    for x in (-1, 0, 1):
        right.axvline(x, color='#94aeb1', lw=1., ls='--' if x else '-')
    for i, row in enumerate(rows):
        release = row['release']
        y = 2-i
        lo, hi = float(row['low_lower']), float(row['high_upper'])
        right.plot([lo, hi], [y, y], lw=8, color=INK, solid_capstyle='butt')
        right.text((lo+hi)/2, y+.21, f'{math.floor(lo*1000)/1000:+.3f} to {math.ceil(hi*1000)/1000:+.3f}%', color=INK, ha='center',
                   fontsize=10)
        bottom = .257+(y+.1)*.392/3
        left = fig.add_axes([.106, bottom, .324, .392*.80/3])
        left.axhline(0., color='#bdcdd0', lw=.8)
        for axis, color in (('x', GOLD), ('z', TEAL)):
            data = [s for s in sectors if s['release'] == release and s['axis'] == axis]
            points = [float(s['start']) for s in data]
            change = [float(s['first'])*refs[release] for s in data]
            left.plot(points+[1.], change+change[:1], color=color, lw=2.)
        left.set(xlim=(0., 1.), ylim=(-.116, .116), xticks=[0, .25, .5, .75, 1], yticks=[-.1, .1])
        left.tick_params(labelbottom=i == 2, colors=MUTED, labelsize=9, length=0, pad=4)
        left.spines[:].set_visible(False)
        left.grid(axis='x', color='#d6e0e1', lw=.8)
        label(.492, bottom+.052, f'{i+7} mm', 11, INK, True, 'center')
    right.set(xlim=(-1.34, 1.34), ylim=(-.5, 2.5), yticks=[], xticks=[-1., -.5, 0., .5, 1.])
    right.spines[:].set_visible(False)
    right.tick_params(colors=MUTED, labelsize=10, length=0, pad=5)
    label(.266, .185, 'Shift as a fraction of one cell', 10.7, INK, ha='center')
    label(.757, .185, 'Signed error (% of partner effect)', 10.7, INK, ha='center')
    label(.045, .102, 'Left curves show 128 values per axis in percentage points. The right bars '
          'include variation between samples,', 10.6, MUTED)
    label(.045, .050, 'the combined effect of the axes and numerical sensitivity. The outlines '
          'and the grid orientation are known.', 10.6, MUTED)
    fig.savefig(destination, dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
