"""The effect of using sixteen nodes on fixed grids and two cancellations."""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt

from .plot_ring_map import INK, MUTED, TEAL, RED, GOLD

PITCHES = (.5, .25, .125)
OLD = '#a25712'


def records(folder, name):
    with (folder/(name+'.csv')).open() as stream:
        return list(csv.DictReader(stream))


def plot(folder: Path, destination: Path):
    comparisons = records(folder, 'gains')
    sides = records(folder, 'side_gains')
    if len(comparisons) != 36 or len(sides) != 72 or any(r['new_decision'] != 'pass'
                                                          for r in comparisons):
        raise ValueError('incomplete cubic comparison')
    fig = plt.figure(figsize=(12., 8.2))
    def text(x, y, s, size=11, color=INK, bold=False, ha='left'):
        fig.text(x, y, s, ha=ha, va='center', fontsize=size, color=color,
                 weight='bold' if bold else 'normal')
    text(.045, .941, 'Sixteen nearby readings kept every tested error below 1%', 19.5, bold=True)
    text(.045, .882, 'Largest absolute errors at three gaps and four placements per spacing. '
         'Both methods use the same grids and known outlines.', 11.1, MUTED)
    text(.045, .806, 'Error in the partner’s effect', 13, bold=True)
    text(.53, .806, 'Circulation error on either rim', 13, bold=True)
    for j, (rows, term, left) in enumerate(((comparisons, 'pct', .114), (sides, 'loop_pct', .605))):
        bottom, height = .506, .254
        ax = fig.add_axes([left, bottom, .344, height])
        ax.spines[:].set_visible(False)
        ax.set(ylim=(-.5, 2.5), yticks=[])
        if j:
            ax.set(xscale='log', xlim=(.00012, 6))
            ax.set_xticks([.001, .01, .1, 1.], ['0.001%', '0.01%', '0.1%', '1%'])
            ax.minorticks_off()
            ax.grid(axis='x', color='#dce6e9')
        else:
            ax.set(xlim=(.78, 1.42))
            ax.set_xticks([.8, 1., 1.2, 1.4], ['0.8%', '1%', '1.2%', '1.4%'])
            ax.axvspan(.78, 1., color='#e7f4f1')
            ax.axvline(1., color=RED, lw=1.25)
        ax.tick_params(axis='x', labelsize=10, pad=7, length=0, labelcolor=MUTED)
        for i, h in enumerate(PITCHES):
            text(left-.01, bottom+height*(2.5-i)/3, f'{h:g} mm', 10.5, INK, True, 'right')
            group = [r for r in rows if float(r['h_mm']) == h]
            values = [max(abs(float(r[p+term])) for r in group) for p in ('old_', 'new_')]
            if not j:
                ax.plot(values, [2.12-i, 1.88-i], lw=1.5, color='#90a5ae', zorder=1)
            for k, (x, color) in enumerate(zip(values, (OLD, TEAL), strict=True)):
                y = 2.12-i-.24*k
                ax.scatter(x, y, color=color, edgecolor='white', s=70, marker='os'[k], zorder=3)
                xpos = x*1.4 if j else x+(.02 if x > 1 else -.02)
                digits = 5 if x < .001 else (4 if x < .1 else 3)
                ax.text(xpos, y, f'{x:.{digits}f}%', color=color, fontsize=10,
                        ha='left' if j or x > 1 else 'right', va='center', weight='bold', bbox=dict(fc='white', ec='none', pad=.1) if j else None)
    for i, (name, c) in enumerate((('Bilinear · 4 readings', OLD), ('Cubic · 16 readings', TEAL))):
        x = .058+i*.25
        fig.add_artist(plt.Line2D([x], [.412], marker='os'[i], color=c, ms=7))
        text(x+.016, .412, name, 10.8, c, True)
    text(.545, .412, 'The circulation scale increases tenfold at each tick.', 10.4, MUTED)
    fig.add_artist(plt.Line2D([.045, .96], [.37, .37], lw=1, color='#c6d7df'))
    text(.045, .321, 'Why a closer reading can give a larger final error', 13.3, bold=True)
    text(.045, .269, 'At 9 mm the ideal map underestimated the slowing. With a 0.5 mm grid shifted '
         'half a cell in x, bilinear sampling hid part of that bias.', 10.9, MUTED)
    sample, = [r for r in comparisons if r['release'] == 'gap_high' and float(r['h_mm']) == .5
               and float(r['phase_x']) == .5 and float(r['phase_z']) == 0]
    for col, label in zip((.045, .38, .625, .888), ('Method', 'Ideal error', 'Sampling contribution',
                                                    'Final error'), strict=True):
        text(col, .201, label, 10.8, MUTED, True, 'left' if col == .045 else 'center')
    for i, (p, label, c) in enumerate((('old_', 'Bilinear', OLD), ('new_', 'Cubic', TEAL))):
        y = .142-.059*i
        total, added = (float(sample[p+key]) for key in ('pct', 'change_pct'))
        text(.045, y, label, 11.6, c, True)
        for x, val, suffix in ((.38, total-added, '%'), (.625, added, ' points'), (.888, total, '%')):
            text(x, y, f'{val:+.3f}'.replace('-', '−')+suffix, 11.5, c, True, 'center')
    fig.savefig(destination, dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
