"""Show the two initial thresholds and distinguish the nine sampled releases."""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

INK = '#153347'
TEXT = '#465f70'
AREA = '#006f70'
PEAK = '#ae421f'
BAND = '#eaf0f6'
GOLD = '#ffdf95'
LABELS = {'nominal': 'Nominal', 'gap_low': 'Gap 7 mm', 'gap_high': 'Gap 9 mm',
          'core_low': 'Core 1.8 mm', 'core_high': 'Core 2.2 mm',
          'tilt_low': 'Tilt 25°', 'tilt_high': 'Tilt 35°'}


def half(folder, name):
    with (folder/name).open() as stream:
        return [row for row in csv.DictReader(stream) if float(row['fraction']) == .5]


def plot(folder: Path, destination: Path):
    rows = sorted(half(folder, 'comparison.csv'), key=lambda r: float(r['area']))
    samples = half(folder, 'samples.csv')
    low, high = min(float(s['gamma']) for s in samples), max(float(s['gamma']) for s in samples)
    if len(rows) != 7 or len(samples) != 9 or any(r['order'] != 'positive' for r in rows):
        raise ValueError('expected the seven resolved R350 comparisons')
    fig = plt.figure(figsize=(12.5, 8.9))

    def label(x, y, text, size=11, color=INK, weight='normal', ha='left'):
        fig.text(x, y, text, fontsize=size, color=color, weight=weight, va='center', ha=ha)

    label(.045, .945, 'The section can shrink while its peak weakens', 22, weight='bold')
    label(.045, .895, 'Initial change at the facing section   •   Area enclosing half the release circulation',
          12, TEXT)
    x0, width = .177, .767
    ax = fig.add_axes([x0, .420, width, .37])
    ax.set(xlim=(2340, 4080), ylim=(6.39, -.61), yticks=[], xticks=range(2400, 4001, 200))
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, colors=TEXT, pad=7)
    ax.axvspan(low, high, color=BAND)
    for i, row in enumerate(rows):
        name = row['geometry']
        y = .420+.37*(6.5-i)/7
        label(.045, y, LABELS[name], weight='bold' if name == 'nominal' else 'normal')
        ax.axhline(i, color='#c7d5dd', lw=.7)
        a, p = float(row['area']), float(row['peak'])
        ax.plot([a, p], [i, i], lw=6, color=GOLD, solid_capstyle='butt')
        for x, color, shape, direction, align in [(a, AREA, 'o', -1, 'right'), (p, PEAK, 'D', 1, 'left')]:
            ax.scatter(x, i, color=color, marker=shape, s=52, zorder=4)
            ax.annotate(f'{x:,.0f}', (x, i), xytext=(direction*6, 11), textcoords='offset points',
                        ha=align, va='center', color=color, weight='bold', fontsize=10.5)
        strengths = [float(s['gamma']) for s in samples if s['geometry'] == name]
        ax.scatter(strengths, [i]*len(strengths), s=42, facecolors='white', edgecolors=INK, lw=1.4, zorder=3)
    ax.set_xlabel('Circulation per ring (mm²/s)', color=TEXT, labelpad=8, fontsize=11)
    keys = [Line2D([], [], marker='o', ls='', color=AREA, ms=8),
            Line2D([], [], marker='D', ls='', color=PEAK, ms=7),
            Line2D([], [], marker='o', ls='', color=INK, mfc='white', mew=1.4, ms=7),
            Patch(color=BAND)]
    fig.legend(keys, ['Area starts shrinking', 'Peak starts strengthening', 'Archived release', '±10% of 3,600'],
               loc='center left', bbox_to_anchor=(.037, .837), frameon=False, ncol=4,
               fontsize=11, labelcolor=INK, handletextpad=.4, columnspacing=2.4)

    # Magnify a single interval inside the reference band, using the same units.
    example = next(r for r in rows if r['geometry'] == 'gap_high')
    a, p = float(example['area']), float(example['peak'])
    label(.045, .294, '9 mm gap', 14, weight='bold')
    label(x0, .294, 'As circulation increases, the area changes direction first.', 12, TEXT)
    zoom = fig.add_axes([x0, .112, width, .119])
    zoom.set(xlim=(3760, 3920), ylim=(0, 2), yticks=[], xticks=[3760, a, p, 3920],
             xticklabels=['3,760', f'{a:,.1f}', f'{p:,.1f}', '3,920'])
    zoom.tick_params(length=0, colors=TEXT, pad=7, labelsize=10.5)
    zoom.spines[:].set_visible(False)
    zoom.axvspan(3760, 3920, color='#f0f4f6')
    zoom.axvspan(a, p, color=GOLD)
    zoom.axhline(1, color='white', lw=2.6)
    for x, color, marker, y in [(a, AREA, 'o', 1.5), (p, PEAK, 'D', .5)]:
        zoom.axvline(x, color=color, lw=1.4)
        zoom.scatter(x, y, color=color, marker=marker, s=52, zorder=4)
    for y, name in [(1.5, 'Area'), (.5, 'Peak')]:
        label(.045, .112+.119*y/2, name, 11, weight='bold')
    for x, upper, lower in [((3760+a)/2, 'Grows', 'Weakens'), ((a+p)/2, 'Shrinks', 'Weakens'),
                             ((p+3920)/2, 'Shrinks', 'Strengthens')]:
        for y, word in [(1.5, upper), (.5, lower)]:
            zoom.text(x, y, word, ha='center', va='center', color=INK, fontsize=11,
                      weight='bold' if a < x < p else 'normal')
    label(.045, .029, 'Thresholds are calculated at fixed geometry. Numerical uncertainty is less than 0.50 mm²/s per threshold.',
          10, TEXT)
    fig.savefig(destination, dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
