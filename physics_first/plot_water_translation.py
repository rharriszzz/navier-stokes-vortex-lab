"""R320. A slice through the temperature wave and its signed pressure rates."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np

INK = '#143048'
GRAY = '#435f70'
LINE = '#d5e1e7'
RISE = '#b3421e'
FALL = '#1266a1'
TEAL = '#007969'


def style(ax, ticks):
    ax.set_xlim(0, 10)
    ax.set_xticks(np.arange(0, 11, 2))
    ax.set_yticks(ticks)
    ax.tick_params(length=0, pad=6, labelsize=10, colors=GRAY)
    ax.spines[:].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis='y', color=LINE, lw=.8)


def plot(folder: Path, output: Path):
    grid = json.loads((folder/'controls.json').read_text())['grids'][-1]
    n = grid['n']
    x = np.linspace(0, 10, n+1)
    with np.load(folder/'rates.npz') as archive:
        rows = {}
        for key in grid['rates']:
            row = archive[f'{key}_{n}'][0]
            rows[key] = np.r_[row, row[0]]

    fig = plt.figure(figsize=(13.3, 6.3), facecolor='white')

    def label(x, y, text, size=11, color=GRAY, weight='normal', align='left'):
        fig.text(x, y, text, fontsize=size, color=color, weight=weight, ha=align)

    label(.037, .91, 'A moving temperature wave creates a false pressure signal', 21, INK, 'bold')
    label(.037, .842, 'Uniform velocity carries water at 101,325 Pa. With no compression or heat '
          'exchange, pressure should stay constant in every cell.', 12)
    fig.add_artist(plt.Line2D([.502]*2, [.07, .775], transform=fig.transFigure, color=LINE))
    label(.037, .728, 'Along the row at y = 0', 15, INK, 'bold')
    label(.037, .668, f'Original enthalpy flux on a {n} × {n} grid')
    label(.037, .583, 'Temperature  (°C)', 10.5, TEAL, 'bold')
    temp = fig.add_axes([.08, .436, .38, .12])
    style(temp, [18, 20, 22])
    temp.tick_params(labelbottom=False)
    temp.plot(x, 20+2*np.cos(x*np.pi/5), lw=2.3, color=TEAL)
    label(.037, .353, 'Initial pressure rate  (Pa/s)', 10.5, INK, 'bold')
    ax = fig.add_axes([.08, .13, .38, .194])
    style(ax, [-250, 0, 250])
    ax.set_ylim(-310, 310)
    ax.axhline(0, lw=1, color=GRAY)
    y = rows['original']
    for sign, tint in ((1, RISE), (-1, FALL)):
        ax.fill_between(x, 0, y, where=sign*y >= 0, lw=0, color=tint, alpha=.15, interpolate=True)
        line, = ax.plot(x, y, color=tint, lw=2.3)
        line.set_clip_path(Rectangle((0, 0), 10, sign*310, transform=ax.transData))
    label(.27, .043, 'Distance along the row  (cm)', 10.5, align='center')

    label(.538, .728, 'What contributes to the error?', 15, INK, 'bold')
    label(.538, .668, 'Each trace has its own scale. Values are RMS over the grid.')
    for j, (key, text, factor, unit) in enumerate((
            ('volume', 'Curvature of the constant-pressure curve', 1, 'Pa/s'),
            ('interpolation', 'Choice of internal energy interpolation', 1, 'Pa/s'),
            ('pressure', 'Excess pressure work in the original flux', 1.e6, 'µPa/s'))):
        top = .562-.186*j
        val = grid['rates'][key]['rms']*factor
        label(.538, top, text, 11, INK, 'bold')
        label(.956, top, f'{val:.4g} {unit}', 12, INK, 'bold', 'right')
        small = fig.add_axes([.54, top-.132, .415, .102])
        small.set_xlim(0, 10)
        small.axis('off')
        small.axhline(0, lw=.85, color=LINE)
        small.plot(x, rows[key], color=TEAL, lw=2.1)
    with output.open('xb') as f:
        fig.savefig(f, format='png', dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.output)
