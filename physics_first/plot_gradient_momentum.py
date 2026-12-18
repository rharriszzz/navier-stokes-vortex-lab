"""R315. Compare refinement on smooth waves with a signed polynomial example."""
import argparse
from fractions import Fraction
import json
from pathlib import Path

import matplotlib.pyplot as plt

INK, GRAY, GRID = '#142f44', '#445f70', '#dbe4e9'
ORANGE, TEAL = '#b04120', '#087565'


def plot(report, path):
    fig = plt.figure(figsize=(13.5, 5.9))
    fig.text(.04, .9, 'A small circulation error can hide a force in the wrong direction',
             weight='bold', size=20, color=INK)
    fig.text(.04, .83, 'Two tests of the same momentum correction at uniform pressure and density',
             size=12, color=GRAY)
    left = fig.add_axes([.094, .235, .333, .411])
    right = fig.add_axes([.64, .235, .318, .411])
    for ax, title, subtitle in (
        (left, 'Two smooth waves', 'RMS error relative to the coarsest grid'),
        (right, 'A face centered on a stagnation point', 'Horizontal acceleration averaged across one face'),
    ):
        ax.text(0, 1.21, title, color=INK, weight='bold', size=14, transform=ax.transAxes)
        ax.text(0, 1.09, subtitle, color=GRAY, size=11, transform=ax.transAxes)
        ax.tick_params(length=0, pad=7, labelsize=11, colors=INK)
        ax.set_axisbelow(True)
        for spine in ax.spines.values():
            spine.set_visible(False)

    waves = report['waves']
    left.set_yscale('log', base=2)
    left.set(ylim=(1/420, 1.6), xlim=(-.08, 2.97), xticks=[0, 1, 2],
             xticklabels=['h', 'h/2', 'h/4'], yticks=[4**-j for j in range(5)],
             yticklabels=['1', '1/4', '1/16', '1/64', '1/256'])
    left.grid(axis='y', color=GRID)
    for key, name, color, marker in [('acceleration', 'Acceleration', ORANGE, 'o'),
                                      ('reconstructed', 'Curl of error', TEAL, 's')]:
        ratios = [wave[key]['rms']/waves[0][key]['rms'] for wave in waves]
        left.plot([0, 1, 2], ratios, lw=2.7, color=color, marker=marker, ms=7)
        left.text(2.1, ratios[-1], f'{name}\n≈ 1/{1/ratios[-1]:.0f}', va='center',
                  weight='bold', color=color, size=11)
    left.set_xlabel('Grid spacing', labelpad=9, color=INK, size=11)

    case = next(r for r in report['forces'] if r['field'] == 'curved' and r['h'] == '1')
    right.set(xlim=(-.375, .122), ylim=(-.49, 2.49), yticks=[2, 1, 0], xticks=[],
              yticklabels=['Exact mean', 'Original grid', 'Corrected grid'])
    right.axvline(0, lw=1.3, color=INK)
    for y, key, color in [(2, 'exact', TEAL), (1, 'R301', GRAY), (0, 'corrected', ORANGE)]:
        value = Fraction(case[key])
        right.barh(y, float(value), height=.48, color=color)
        label = ('+' if value > 0 else '−')+str(abs(value))
        right.annotate(label, (float(value), y), xytext=(7 if value > 0 else -7, 0),
                       textcoords='offset points', ha='left' if value > 0 else 'right',
                       va='center', color=color, size=12, weight='bold')
    right.text(0, -.66, '0', color=INK, size=11, ha='center')
    right.set_xlabel('Dimensionless acceleration at h = 1', labelpad=27, color=INK, size=11)
    fig.text(.04, .055, 'Each halving cuts curl error about 16-fold and acceleration error 4-fold.',
             size=10.8, color=INK)
    fig.text(.543, .055, 'The corrected mean has three times the true magnitude and opposite sign.',
             size=10.8, color=INK)
    fig.savefig(path, dpi=140, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('controls', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.output.exists():
        parser.error('output exists')
    plot(json.loads(args.controls.read_text()), args.output)
