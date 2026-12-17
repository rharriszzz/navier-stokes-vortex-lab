"""Illustrate the R305 vortex orientations and plot the measured rate ratios."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

INK, MUTED, GRID = '#132F42', '#486173', '#DCE6EC'
LOSS, GAIN = '#B94213', '#006B94'


def streamlines(ax, a, b, angle, color):
    """Show nested ellipses with counterclockwise arrows. Grid is schematic."""
    theta = np.deg2rad(angle)
    c, s = np.cos(theta), np.sin(theta)

    def point(t, r):
        return r*np.array([a*c*np.cos(t)-b*s*np.sin(t), a*s*np.cos(t)+b*c*np.sin(t)])

    ax.set(xlim=(-26, 26), ylim=(-20, 20), aspect='equal')
    ax.set_axis_off()
    for d in range(-24, 25, 6):
        ax.axvline(d, color=GRID, lw=.7)
        ax.axhline(d, color=GRID, lw=.7)
    t = np.linspace(0, 2*np.pi, 301)
    ax.plot(*point(np.array([0, np.pi]), 1.1), color=MUTED, lw=1.1, ls='--')
    for r in (1, .72, .43, .16):
        ax.plot(*point(t, r), color=color, lw=1.6 if r < 1 else 1, alpha=.6 if r == 1 else 1)
    for start in (np.pi/2, 3*np.pi/2):
        ax.annotate('', xy=point(start+.13, .72), xytext=point(start-.13, .72),
                    arrowprops=dict(arrowstyle='-|>', lw=1.6, color=color,
                                    mutation_scale=15, shrinkA=0, shrinkB=0))


def plot(source: Path, output: Path):
    data = json.loads(source.read_text())
    if data['stop'] != 'static comparison complete':
        raise ValueError('incomplete comparison')
    ratios = {(row['h_m']*1000, row['angle_deg']): 100*row['relative_to_diffusion']
              for row in data['cases'] if row['method'] == 'R302'}
    spacings = sorted({h for h, _ in ratios}, reverse=True)
    fig = plt.figure(figsize=(11.7, 6.5), facecolor='white')
    fig.text(.045, .91, 'Reversing the tilt reverses the false torque',
             color=INK, fontsize=21, weight='bold')
    fig.text(.045, .85, 'Both vortices turn counterclockwise. No external torque acts on either one.',
             color=MUTED, fontsize=12)
    for off, angle, label, color in [(.52, 22.5, '+22.5°   ·   Loss', LOSS),
                                      (.19, -22.5, '−22.5°   ·   Gain', GAIN)]:
        ax = fig.add_axes([.04, off, .23, .266])
        streamlines(ax, 1000*data['major_m'], 1000*data['minor_m'], angle, color)
        fig.text(.155, off-.038, label, ha='center', color=color, size=12, weight='bold')

    fig.text(.615, .755, 'Two-interval rule    /    Fractional angular momentum rate',
             ha='center', color=INK, weight='bold', size=13)
    fig.text(.615, .705, 'Percent of the Gaussian diffusion rate scale, by grid spacing',
             ha='center', color=MUTED, size=11)
    ax = fig.add_axes([.285, .16, .66, .505])
    ax.set(xlim=(-10, 10), ylim=(-.44, 2.72))
    ax.set_axis_off()
    ax.axvline(0, ymin=.045, ymax=.84, color=MUTED, lw=1.2, zorder=0)
    for index, h in enumerate(spacings):
        y = 2-index
        ax.text(0, y+.35, f'{h:g} mm', color=INK, va='center', ha='center', weight='bold',
                fontsize=11, bbox=dict(facecolor='white', edgecolor='none', pad=3))
        for angle, color in [(22.5, LOSS), (-22.5, GAIN)]:
            ratio = ratios[h, angle]
            ax.barh(y, ratio, height=.24, color=color)
            ax.text(ratio+np.sign(ratio)*.23, y, f'{ratio:+.3f}%'.replace('-', '−'),
                    color=color, va='center', ha='left' if ratio > 0 else 'right',
                    weight='bold', size=12)
    fig.add_artist(plt.Line2D([.045, .955], [.118, .118], color=GRID))
    fig.text(.045, .055, 'Torque was zero within roundoff at 0° and 45° for both rules '
             'and at all four angles for the one-interval rule.', color=MUTED, size=11)
    fig.savefig(output, dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.source, args.output)
