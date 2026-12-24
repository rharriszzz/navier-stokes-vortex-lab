"""Plot both isolated half-circulation width histories and the turn of the long axis."""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse
import numpy as np


INK = '#132f46'
TEXT = '#455f73'
TEAL = '#00766e'
RUST = '#ad431c'
GRID = '#d7e3e9'


def half(folder, name):
    with (folder/(name+'.csv')).open() as stream:
        return {(row['region'], int(row['frame'])): row for row in csv.DictReader(stream)
                if row['fraction'] == '0.5'}


def plot(folder, destination):
    values = half(folder, 'series')
    moments = half(folder, 'moments')
    fig = plt.figure(figsize=(13, 8.7))

    def label(x, y, text, color=INK, size=11, weight='normal', align='left'):
        fig.text(x, y, text, color=color, fontsize=size, weight=weight, ha=align, va='center')

    label(.044, .941, 'A single ring flattens as its cross section grows', size=22, weight='bold')
    label(.044, .885, 'Change since release (%)   •   At release the two outlines coincide and enclose half the ring’s circulation.',
          TEXT, 12)
    for x, region, title in [(.066, 'marked', 'Following the same water'),
                             (.548, 'fixed', 'Enclosing the same circulation')]:
        ax = fig.add_axes([x, .428, .322, .335])
        ax.set_title(title, loc='left', fontsize=14, weight='bold', color=INK, pad=13)
        ax.set(xlim=(0, 20.15), xticks=range(0, 21, 5), ylim=(-4.7, 6.4), yticks=range(-4, 7, 2))
        ax.set_xlabel('Time (ms)', color=TEXT, labelpad=6)
        ax.spines[:].set_visible(False)
        ax.grid(axis='y', color=GRID)
        ax.axhline(0, lw=1, color='#879aa8')
        ax.tick_params(length=0, colors=TEXT, pad=6)
        history = [values[region, j] for j in range(41)]
        time = [1000*float(row['time_s']) for row in history]
        for key, name, color in [('major', 'Long axis', RUST), ('area', 'Area', INK),
                                 ('minor', 'Short axis', TEAL)]:
            series = [float(row[key]) for row in history]
            ax.plot(time, series, color=color, lw=2.6, ls='--' if key == 'area' else '-')
            ax.scatter(time[1::4]+[20], series[1::4]+series[-1:], s=22, color='white',
                       edgecolors=color, linewidths=1.5, zorder=4, clip_on=False)
            text = f'{name}\n{series[-1]:+.2f}%'.replace('-', '−')
            ax.text(20.7, series[-1], text, color=color, weight='bold', va='center', fontsize=11)

    fig.add_artist(plt.Line2D([.044, .956], [.342, .342], transform=fig.transFigure, color=GRID))
    label(.044, .302, 'The long axis turns', size=14, weight='bold')
    label(.237, .302, 'Equivalent ellipses at fixed circulation, aligned at their centers and drawn to scale.', TEXT)
    for cx, j in zip(np.linspace(.116, .884, 5), (0, 1, 10, 20, 40), strict=True):
        m = moments['fixed', j]
        angle = float(m['angle'])
        a, b = [float(m[k]) for k in ('major', 'minor')]
        ax = fig.add_axes([cx-.064, .121, .128, .145])
        ax.set(aspect='equal', xlim=(-2., 2.), ylim=(-2., 2.))
        ax.axis('off')
        ax.add_patch(Ellipse((0., 0.), 2*a, 2*b, angle=np.degrees(angle), edgecolor='#5e7a8d',
                             lw=1.4, facecolor='#eff5f7'))
        ax.plot([-1.95, 1.95], [0, 0], ls=':', lw=1.3, color='#819aaa')
        for phi, length, color in ((angle+np.pi/2, b, TEAL), (angle, a, RUST)):
            ax.plot(*np.outer([np.cos(phi), np.sin(phi)], [-length, length]), lw=2.4, color=color)
        turn = abs(float(values['fixed', j]['turn_deg']))
        label(cx, .094, f'{float(m["time_s"])*1000:g} ms  ·  {turn:.1f}°', weight='bold', align='center')
    label(.044, .04, 'Angles measure clockwise turn from release. The short axis is already smaller 0.5 ms after release.',
          TEXT, 11)
    fig.savefig(destination, dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
