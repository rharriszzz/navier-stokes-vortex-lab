"""Draw the release field for context and plot saved R339 contour levels and rates."""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np

from .ring_radius import Section


def signed(x):
    return f'{x:+.3f}'.replace('-', '−')


def plot(folder: Path, destination: Path):
    with (folder/'comparison.csv').open() as f:
        data = {(float(r['gap_mm']), r['case'], float(r['fraction'])): r for r in csv.DictReader(f)}
    ink, muted = '#112f42', '#4b6373'
    inward, outward = '#007666', '#b94b1d'
    fig, (section, rates) = plt.subplots(1, 2, figsize=(12, 4.95),
                                        gridspec_kw={'width_ratios': [1.2, 1]})
    fig.subplots_adjust(left=.04, right=.968, top=.69, bottom=.215, wspace=.27)
    fig.text(.04, .90, 'Does the same circulation fit in less space?', fontsize=19, weight='bold', color=ink)
    fig.text(.04, .82, 'The white contour follows a level of rotation. We adjust that level to keep half the original circulation of one ring.',
             fontsize=11, color=muted)
    style = dict(loc='left', fontsize=12, color=ink, weight='bold', pad=12)
    section.set_title('Facing cores at release  ·  8 mm gap', **style)
    field = Section(.008, True)
    x, z = np.meshgrid(np.linspace(-8, 8, 641), np.linspace(-3.6, 3.6, 289))
    points = np.c_[x.ravel()/1000, np.zeros(x.size), field.origin[2]+z.ravel()/1000]
    w = field.vorticity(points)[:, 1].reshape(x.shape)
    palette = LinearSegmentedColormap.from_list('signed', ['#9e4021', '#f6c8a6', '#f4f7f8',
                                                           '#87c8d3', '#005578'])
    section.imshow(w, cmap=palette, vmin=-290, vmax=290, origin='lower',
                   extent=(-8.0125, 8.0125, -3.6125, 3.6125))
    section.axvline(0, color=muted, ls=':', lw=1.2)
    for fraction, width in [(.25, 1.), (.75, 1.), (.50, 2.6)]:
        level = float(data[8, 'pair', fraction]['level_s'])
        section.contour(x, z, w, levels=[level], colors=['white' if fraction == .5 else ink],
                        linewidths=[width], linestyles=['-' if fraction == .5 else ':'])
    section.text(-4.06, .05, '50%', ha='center', va='center', color='white', weight='bold')
    section.text(4, .05, 'Partner', ha='center', va='center', color='white', weight='bold')
    section.text(0, -3.15, 'Midplane', ha='center', fontsize=9, color=ink,
                 bbox=dict(boxstyle='square,pad=.12', facecolor='#f4f7f8', edgecolor='none'))
    section.set(xticks=[-8, -4, 0, 4, 8], yticks=[], xlabel='Position across the gap (mm)')
    section.tick_params(length=0, colors=muted, pad=7)
    section.xaxis.label.set_color(muted)
    section.spines[:].set_visible(False)
    rates.set_title('Initial area change  ·  mm²/s', **style)
    rates.set(xlim=(-2.2, 10.5), ylim=(-.55, 2.55), yticks=[0, 1, 2],
              yticklabels=['9 mm', '8 mm', 'Alone'], xticks=np.arange(-2, 11, 2))
    rates.spines[:].set_visible(False)
    rates.tick_params(length=0, colors=muted, pad=8)
    rates.set_axisbelow(True)
    rates.grid(axis='x', color='#dce4e8', lw=.7)
    rates.axvline(0, color=ink, lw=1)
    for y, key in enumerate([(9, 'pair'), (8, 'pair'), (8, 'isolated')]):
        value = float(data[*key, .5]['area_rate_mm2_s'])
        color = inward if value < 0 else outward
        rates.barh(y, value, color=color, height=.39)
        rates.text(max(value, 0)+.18, y, signed(value), va='center', color=color,
                   fontsize=11, weight='bold')
    rates.text(.02, -.25, '←  Shrinking', color=inward, transform=rates.transAxes)
    rates.text(.52, -.25, 'Spreading  →', color=outward, transform=rates.transAxes)
    fig.text(.04, .028, 'Blue and orange show opposite rotation. Dotted contours enclose 25% and 75%. The bars describe one instant.',
             color=muted, fontsize=9.6)
    fig.savefig(destination, dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
