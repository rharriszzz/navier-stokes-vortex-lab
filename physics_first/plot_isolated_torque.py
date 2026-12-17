"""Draw the two divergence-free R304 fields and the measured corner torques."""
import argparse
from fractions import Fraction
import json
from pathlib import Path

import matplotlib.pyplot as plt


def signed(value):
    return f'{Fraction(value):+}'.replace('-', '−')


def plot(source: Path, output: Path):
    cases = json.loads(source.read_text())['cases']['stream']
    ink, muted, blue, orange = '#132F42', '#496174', '#0068A0', '#B63B08'
    fig = plt.figure(figsize=(10.8, 5.6), facecolor='white')
    fig.text(.05, .898, 'A mirror image reverses the false torque',
             color=ink, size=20, weight='bold')
    fig.text(.05, .832, 'Dimensionless flow   /   Uniform density   /   '
             'Zero divergence and zero applied torque',
             color=muted, size=11)
    for k, (key, title) in enumerate([('original', 'Original flow'), ('reflected', 'Reflected flow')]):
        field = cases[key]
        row = field['R302']
        ax = fig.add_axes([.04+.48*k, .14, .44, .55])
        ax.set_title(title+'     ·     Net torque  '+signed(row['torque_rates']),
                     fontsize=13, color=ink, pad=12, weight='bold')
        ax.set(xlim=(4.15+k, 8.85+k), ylim=(4.25, 7.75), aspect='equal')
        ax.set_axis_off()
        for i in range(4, 11):
            ax.axvline(i+.5, lw=1, color='#D9E3E9')
            ax.axhline(i+.5, lw=1, color='#D9E3E9')
        for component in ('u', 'v'):
            for x, y, velocity in field[component]:
                dx, dy = (1, 0) if component == 'u' else (0, 1)
                speed = float(Fraction(velocity))
                ax.quiver(x+dx/2, y+dy/2, dx*speed, dy*speed, angles='xy',
                          scale_units='xy', scale=2.3, pivot='middle', width=.014,
                          color=blue, headlength=2.7, headaxislength=2.7, headwidth=2.7, zorder=3)
        for x, y, torque in row['torque_by_corner']:
            ax.scatter(x+.5, y+.5, s=105, color=orange, edgecolor='white', zorder=4)
            ax.annotate(signed(torque), (x+.5, y+.5), xytext=(0, 16 if y == 6 else -16),
                        textcoords='offset points', ha='center', va='center', color=orange,
                        weight='bold', size=12, bbox=dict(facecolor='white', edgecolor='none', pad=1))
    fig.text(.5, .057, 'Arrows show face velocities. Orange dots mark the only corners '
             'where the two momentum fluxes differ.', ha='center', color=muted, size=11)
    fig.savefig(output, dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.source, args.output)
