"""R330. Plot the saved signed pressure differences and the two rounding paths."""
import argparse
import csv
from fractions import Fraction
import json
from math import ulp
from pathlib import Path

import matplotlib.pyplot as plt

from .plot_isobar_budget import COLD, GRAY, INK, LINE, MID, WARM


def plot(source: Path, output: Path):
    control = json.loads((source/'controls.json').read_text())
    with (source/'phases.csv').open() as stream:
        rows = [{k: float(v) for k, v in row.items()} for row in csv.DictReader(stream)]
    if [r['phase'] for r in rows] != list(range(128)):
        raise ValueError('expected 128 phases')
    delta = [r['packed_pressure']-r['direct_pressure'] for r in rows]
    bad = [k for k, d in enumerate(delta) if abs(d) >= control['limit_Pa']]
    if bad != [62, 66] or bad != control['violations'] or delta != [r['change'] for r in rows]:
        raise ValueError('changed pressure comparison')

    fig = plt.figure(figsize=(12, 7.6), facecolor='white')

    def text(x, y, label, size=11, color=GRAY, weight='normal'):
        fig.text(x, y, label, fontsize=size, color=color, weight=weight)

    text(.047, .93, f'One step in density changes the pressure by {abs(delta[62])*1.e6:.2f} µPa', 20, INK, 'bold')
    text(.047, .876, 'Rounding the absolute values before subtraction changes the reading by more than 10 µPa at two phases.', 12)
    text(.047, .79, 'Pressure change across the 128 × 128 grid', 13, INK, 'bold')
    text(.636, .79, 'Repacked minus direct  (µPa)')
    ax = fig.add_axes([.083, .485, .861, .266])
    ax.spines[:].set_visible(False)
    ax.set_xlim(-1, 128)
    ax.set_ylim(-15, 12)
    ax.set_yticks([-10, -5, 0, 5, 10])
    ax.set_xticks([0, 16, 32, 48, 64, 80, 96, 112, 127])
    ax.tick_params(length=0, pad=7, colors=GRAY)
    ax.axhspan(-10, 10, color='#f1f6f8')
    for y in (-10, 10):
        ax.axhline(y, color=GRAY, lw=1, ls=(0, (5, 4)))
    ax.axhline(0, color=LINE)
    for k, value in enumerate(delta):
        color = WARM if k in bad else COLD
        ax.vlines(k, 0, value*1.e6, lw=2, color=color)
        ax.plot(k, value*1.e6, 'o', ms=6 if k in bad else 3, color=color)
    ax.text(69, -13.2, f'{delta[62]*1.e6:.2f} µPa at 62 and 66'.replace('-', '−'),
            color=WARM, weight='bold', fontsize=11)
    ax.set_xlabel('Phase index along the wave', labelpad=8, color=GRAY, fontsize=11)

    text(.047, .332, 'How the midpoint density rounds', 13, INK, 'bold')
    text(.047, .285, 'The endpoints are adjacent binary64 densities.')
    axis = fig.add_axes([.061, .095, .391, .163])
    axis.set(xlim=(-.04, 1.04), ylim=(-.3, 1.35))
    axis.axis('off')
    r = rows[bad[0]]
    lower = r['packed_rho_mid']
    rho = control['heos']['rho']
    axis.axvline(.5, color=LINE, ls='--', lw=1.2)
    for j, (name, color) in enumerate([('packed', WARM), ('direct', MID)]):
        x = Fraction(rho)+Fraction(r[name+'_dr'])/2
        fraction = float((x-Fraction(lower))/Fraction(ulp(lower)))
        if (float(x) != r[name+'_rho_mid'] or float(x) != lower+j*ulp(lower)
                or (j == 0 and fraction != .5)):
            raise ValueError('midpoint rounding')
        axis.hlines(j, 0, 1, color=LINE)
        axis.plot([0, 1], [j, j], '|', color=GRAY, ms=12)
        axis.plot(fraction, j, 'o', color=color, ms=7)
        axis.annotate('', (j, j), (fraction, j), arrowprops=dict(arrowstyle='->',
                      color=color, lw=2, mutation_scale=14))
        label = 'Repacked at 50% (tie)' if j == 0 else f'Direct at {fraction:.1%}'
        axis.text(.95 if j == 0 else .03, j+.10, label, ha='right' if j == 0 else 'left',
                  fontsize=10.2, color=color, weight='bold')
    text(.057, .062, 'Lower density', 10.5)
    text(.354, .062, 'Higher density', 10.5)

    text(.529, .332, 'Why the pressures separate', 13, INK, 'bold')
    text(.529, .285, 'Each reading differs from its own decimal reference.')
    for j, (label, name, color) in enumerate([('Direct', 'direct', MID), ('Repacked', 'packed', WARM)]):
        y = .212-.061*j
        text(.529, y, label, 11.6, INK)
        text(.652, y, f"{r[name+'_error']*1.e6:+.3f} µPa".replace('-', '−'), 12, color, 'bold')
    smooth = sum(r[k] for k in ('density', 'energy', 'smooth'))
    text(.529, .062, f'The decimal readings differ by only {abs(smooth)*1.e6:.3f} µPa.', 11)
    fig.savefig(output, dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.source, args.output)
