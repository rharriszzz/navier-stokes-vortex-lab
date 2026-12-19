"""R328. Compare the pressure bias, initial acceleration and curl by wave phase."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from .plot_isobar_budget import COLD, GRAY, INK, LINE, MID, WARM


def profile(path, n):
    with path.open() as stream:
        rows = [row for row in csv.DictReader(stream) if int(row['n']) == n]
    if n != 256 or [int(row['phase']) for row in rows] != list(range(n)):
        raise ValueError('expected finest grid in phase order')
    return rows


def plot(source: Path, output: Path):
    grid = json.loads((source/'controls.json').read_text())['grids'][-1]
    n = grid['n']
    rows = profile(source/'phases.csv', n)
    reference = Path(__file__).resolve().parents[1]/'docs/physics-first/r325'
    bias = np.array([float(row['bias']) for row in profile(reference/'phases.csv', n)])

    def field(name):
        values = np.array([float(row[name]) for row in rows])
        stats = grid['stats'][name]
        np.testing.assert_allclose([values.min(), values.max(), np.sqrt(np.mean(values**2))],
                                   [stats['minimum'], stats['maximum'], stats['rms']],
                                   rtol=1.e-12, atol=0)
        return values

    x, y, curl = (field(k) for k in ('accel_x', 'accel_y', 'curl'))
    h = .10/n
    for m, (axis, a) in enumerate(zip(('x', 'y'), (x, y)), 1):
        rho = np.array([float(row['rho_'+axis]) for row in rows])
        np.testing.assert_allclose((bias-np.roll(bias, -m))/h, rho*a, rtol=0, atol=1.e-8)
    np.testing.assert_allclose((x+np.roll(y, -1)-np.roll(x, -2)-y)/h, curl, rtol=0, atol=1.e-11)
    np.testing.assert_allclose(field('circulation'), curl*h*h, rtol=1.e-12, atol=0)

    fig = plt.figure(figsize=(12, 8.3), facecolor='white')

    def text(left, bottom, label, size=11, color=GRAY, weight='normal'):
        fig.text(left, bottom, label, fontsize=size, color=color, weight=weight)

    text(.045, .933, 'A false pressure difference pushes the water', 22, INK, 'bold')
    text(.045, .882, 'The true pressure is 101,325 Pa throughout. The true acceleration and circulation rate are zero.', 12)
    text(.704, .798, '256 × 256 cells', 13, INK, 'bold')
    text(.704, .735, f'{abs(bias.min()):.2f} Pa', 19, COLD, 'bold')
    text(.704, .696, 'Largest pressure shortfall')
    text(.704, .659, 'from averaging within a cell')

    def panel(bottom, label):
        ax = fig.add_axes([.09, bottom, .563, .162])
        ax.set_xlim(0, 10)
        ax.set_xticks(np.linspace(0, 10, 5))
        ax.set_axisbelow(True)
        ax.grid(color=LINE, lw=.8)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=7, colors=GRAY)
        ax.set_title(label, loc='left', color=INK, weight='bold', pad=10)
        ax.axhline(0, color=GRAY, lw=1)
        return ax

    def line(ax, values, offset, color, fill=False):
        # The plotted coordinate is (x+2y) modulo L. Place all samples at
        # their physical phases and extend once across each periodic cut.
        z = (np.arange(-2, n+1)+offset)*10/n
        values = np.r_[values[-2:], values, values[0]]
        ax.plot(z, values, color=color, lw=2.3, clip_on=True)
        if fill:
            ax.fill_between(z, 0, values, color=color, alpha=.13)

    ax = panel(.633, 'Inferred pressure minus true pressure  (Pa)')
    line(ax, bias, 0, COLD, True)
    ax.set_ylim(-12.7, .8)
    ax.set_yticks([-12, -6, 0])
    ax.set_xticklabels(['22 °C', '20 °C', '18 °C', '20 °C', '22 °C'])

    ax = panel(.377, 'False acceleration  (m/s²)')
    line(ax, y, 1, WARM)
    line(ax, x, .5, MID)
    ax.tick_params(labelbottom=False)
    ax.set_yticks([-1.5, 0, 1.5])
    ax.set_ylim(-1.69, 1.69)
    text(.704, .53, 'Acceleration across the grid', 12, INK, 'bold')
    for j, (axis, name, color) in enumerate((('y', 'Vertical', WARM), ('x', 'Horizontal', MID))):
        value = grid['stats']['accel_'+axis]['rms']
        text(.704, .477-.044*j, f'{name}   {value:.3f} m/s² RMS', 11.4, color, 'bold')
    text(.704, .386, 'Net force and net work vanish.')

    ax = panel(.135, 'Circulation rate per unit area  (10⁻⁶ s⁻²)')
    line(ax, curl*1.e6, 1.5, INK, True)
    ax.set_xlabel('Position along the wave,  x + 2y  (cm)', color=GRAY, labelpad=8)
    ratio = grid['stats']['curl']['order']
    text(.704, .278, 'Last halving of the spacing', 12, INK, 'bold')
    text(.704, .215, f'{2**ratio:.1f}× smaller', 18, INK, 'bold')
    text(.704, .173, 'RMS circulation rate per area')
    text(.704, .136, f"Acceleration fell {2**grid['stats']['accel']['order']:.1f}× in RMS.")
    text(.045, .027, 'Each curve uses the actual position of its cell center, face or loop center. Positive circulation is counterclockwise.', 10.6)
    fig.savefig(output, dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.source, args.output)
