"""R322. Tangent intersection and column powers from the archived water data."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt

from .plot_isobar_budget import COLD, GRAY, INK, LINE, MID, WARM

ROOT = Path(__file__).resolve().parents[1]/'docs/physics-first'


def plot(source: Path, output: Path):
    water = json.loads(source.read_text())['water']
    prior = json.loads((ROOT/'r321/controls.json').read_text())['water']['cases']['ABC']
    with (ROOT/'r320/isobar.csv').open() as f:
        table = list(csv.DictReader(f))
    face = next(a for a in water['pairs']['examples'] if a['phases'] == [0, 128])
    density = [float(a['rho']) for a in table]
    energy = [r*float(a['s']) for r, a in zip(density, table)]
    x, y = density[0], density[-1]
    slope = (energy[-1]-energy[0])/(y-x)

    def height(r, e):
        return (e-energy[0]-slope*(r-x))/1000

    m = face['mass']
    cross = height(m, face['energy'])
    for i in (0, -1):
        z = (m-density[i])*(float(table[i]['slope'])-slope)/1000
        if abs(z-cross) > 1.e-6:
            raise ValueError('tangent intersection')
    before, after = [[3*prior['h']**2*v/1000 for v in row]
                     for row in (prior['demand'], water['cases']['ABC']['internal'])]
    if not x < face['mean'] < m < y or sum(before) <= 0 or abs(sum(after)) > 1.e-10:
        raise ValueError('unexpected energy budget')

    fig = plt.figure(figsize=(13, 6.7), facecolor='white')

    def label(x, y, text, size=11, color=GRAY, weight='normal', align='left'):
        fig.text(x, y, text, fontsize=size, color=color, weight=weight, ha=align)

    label(.04, .915, 'One transfer can satisfy both sides of a water interface', 21, INK, 'bold')
    label(.04, .854, 'At uniform speed and pressure, each cell needs a different ratio of energy change to mass change.', 12.5)
    fig.add_artist(plt.Line2D([.538]*2, [.152, .795], transform=fig.transFigure, color=LINE))
    label(.04, .757, 'Where the two tangents meet', 15, INK, 'bold')
    label(.04, .702, 'Internal energy above the line joining the endpoints  (kJ/m³)')
    ax = fig.add_axes([.09, .259, .40, .401])
    ax.set(xlim=(x-.04, y+.04), ylim=(-60, 1080), yticks=[0, 200, 400, 600, 800],
           xticks=[997.8, 998, 998.2, 998.4, 998.6])
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, colors=GRAY, labelsize=10)
    ax.ticklabel_format(useOffset=False, axis='x')
    ax.grid(axis='y', color=LINE, lw=.75)
    ax.set_axisbelow(True)
    ax.plot(density, list(map(height, density, energy)), lw=3, c=INK)
    ax.plot([face['mean']]*2, [0, cross], ls=':', color=GRAY, lw=1.4)
    ax.plot([m]*2, [0, cross], ls='--', color=MID, lw=1.5)
    for r, color, temp, direction in ((x, WARM, 22, 1), (y, COLD, 18, -1)):
        ax.plot([r, m], [0, cross], color=color, lw=2.5)
        ax.scatter([r], [0], s=42, c=color, zorder=4)
        ax.text(r+direction*.018, 190, f'{temp} °C', color=color, weight='bold', ha='center')
    ax.scatter([m], [cross], s=75, c=MID, zorder=5)
    ax.text(m, cross+70, f'Mass flux ÷ speed   {m:.4f}', color=MID, ha='center', weight='bold', fontsize=11)
    ax.annotate('Water at\n101,325 Pa', xy=(m+.1, 353), xytext=(m+.1, 133), ha='center',
                fontsize=10.5, color=INK, arrowprops=dict(arrowstyle='->', color=INK))
    ax.text(face['mean']-.018, 60, f'Mean   {face["mean"]:.4f}', ha='right', color=GRAY, fontsize=10)
    label(.29, .181, 'Density or mass flux divided by speed  (kg/m³)', 11, align='center')

    label(.571, .757, 'The three columns now balance', 15, INK, 'bold')
    label(.571, .702, 'Internal power per metre of depth  (kW/m)')
    for x0, title in zip((.571, .808, .95), ('Water', 'Centered mass', 'Coupled')):
        label(x0, .606, title, 11.5, INK, 'bold', 'left' if x0 == .571 else 'right')
    for row, (temp, color, a, b) in enumerate(zip((18, 20, 22), (COLD, MID, WARM), before, after)):
        y0 = .532-.069*row
        label(.571, y0, f'{temp} °C', 13, color, 'bold')
        for x0, value in ((.808, a), (.95, b)):
            label(x0, y0, f'{value:+.3f}'.replace('-', '−'), 13, INK, align='right')
    fig.add_artist(plt.Line2D([.571, .95], [.359]*2, transform=fig.transFigure, color=LINE))
    label(.571, .295, 'Net required', 12, INK, 'bold')
    label(.808, .295, f'+{sum(before):.3f}', 14, WARM, 'bold', 'right')
    label(.95, .295, '0 exact', 14, MID, 'bold', 'right')
    label(.571, .181, 'Positive values are gains. Negative values are losses.', 10.5)
    fig.add_artist(plt.Line2D([.04, .96], [.126]*2, transform=fig.transFigure, color=LINE))
    label(.04, .052, 'The new mass flux must also supply the momentum transfers to keep the velocity constant.', 13, INK, 'bold')
    with output.open('xb') as f:
        fig.savefig(f, format='png', dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.source, args.output)
