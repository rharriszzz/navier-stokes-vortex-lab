"""Plot the signed bias and the stricter resolution test at the 7 mm placement."""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from .plot_ring_map import GOLD, INK, MUTED, RED, TEAL


def plot(folder: Path, destination: Path):
    def rows(table):
        with (folder/(table+'.csv')).open() as stream:
            return list(csv.DictReader(stream))

    controls = rows('bernstein')
    roots = {r['boundary']: float(r['upper_mm']) for r in rows('crossings') if r['boundary']}
    samples = [r for r in rows('comparison') if r['readings'] == 'direct']
    a = np.linspace(0, .5, 1001)
    mu = (a/.5)**2
    basis = np.stack(((1-mu)**2, 2*mu*(1-mu), mu**2), axis=1)

    def curve(key):
        return basis @ [float(r[key]) for r in controls]

    fig = plt.figure(figsize=(11.2, 7.15))

    def label(x, y, text, size=11, color=INK, bold=False, align='left'):
        fig.text(x, y, text, fontsize=size, ha=align, va='center', color=color,
                 weight='bold' if bold else 'normal')

    label(.055, .938, 'How much of a 0.5 mm square must we account for?', 19, bold=True)
    label(.055, .88, 'At the 7 mm gap, every reading averages the same area. Only the width '
          'used to reconstruct the velocity changes.', 10.8, MUTED)
    label(.055, .799, 'Overestimate of the second ring’s effect on spreading', 12, bold=True)
    ax = fig.add_axes([.125, .295, .809, .465])
    ax.set(xlim=(0., .5), ylim=(.967, 1.028), xticks=np.arange(6)*.1)
    ticks = [.97, .98, .99, 1., 1.01, 1.02]
    ax.set_yticks(ticks, labels=[f'{y:.2f}%' for y in ticks])
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, labelcolor=MUTED, labelsize=10.5, pad=7)
    ax.grid(axis='y', color='#dbe5e8', lw=.8)
    ax.set_axisbelow(True)
    for lo, hi, text, dark, light in [
            (0., roots['miss'], 'Miss', RED, '#fceee9'),
            (roots['miss'], roots['pass'], 'Undecided', GOLD, '#fcf3de'),
            (roots['pass'], .5, 'Pass', TEAL, '#e6f5f1')]:
        ax.axvspan(lo, hi, color=light, zorder=-3)
        ax.text((lo+hi)/2, .9699, text, color=dark, fontsize=11, ha='center',
                weight='bold', va='center')
    for name in ('miss', 'pass'):
        x = roots[name]
        ax.axvline(x, ymax=.93, lw=.9, color='#b39358', ls=(0, (3, 3)))
        ax.text(x, 1.0263, f'{x:.4f}', color=GOLD, fontsize=10, va='center', ha='center')
    ax.axhline(1., lw=1.35, color=MUTED, ls=(0, (5, 4)))
    ax.fill_between(a, curve('low_pct'), curve('high_pct'), color='#80adbf', alpha=.65, lw=0)
    ax.plot(a, curve('pct'), color=INK, lw=2)
    ax.scatter([float(r['assumed_mm']) for r in samples], [float(r['pct']) for r in samples],
               s=38, color='white', edgecolor=INK, lw=1.5, zorder=4, clip_on=False)
    ax.annotate('Central estimate reaches 1%\nat an assumed width of 0.33585 mm',
                (roots['central'], 1.), xytext=(.058, .985), color=INK, fontsize=10.7,
                arrowprops=dict(arrowstyle='->', color=INK, connectionstyle='arc3,rad=0.16'))
    ax.annotate('1.02176%', (0., curve('pct')[0]), xytext=(.014, 1.013),
                color=INK, fontsize=10.6, weight='bold',
                arrowprops=dict(arrowstyle='->', color=INK, lw=1, shrinkB=6))
    ax.annotate('0.97353%', (.5, curve('pct')[-1]), xytext=(.495, .990),
                color=INK, fontsize=10.6, weight='bold', ha='right',
                arrowprops=dict(arrowstyle='->', color=INK, lw=1, shrinkB=6))
    label(.53, .213, 'Assumed square width (mm)', 11.5, INK, True, 'center')
    label(.055, .134, 'The blue band shows numerical sensitivity. Circles mark independent '
          'reconstructions of the square averages.', 10.5, MUTED)
    label(.055, .084, 'A pass or miss requires the distance from 1% to exceed four times that '
          'sensitivity. The two dividing widths are rounded.', 10.5, MUTED)
    fig.savefig(destination, dpi=150, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.directory, args.destination)
