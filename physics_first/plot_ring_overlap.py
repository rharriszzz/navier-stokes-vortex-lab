"""Plot the water in the two regions of the archived ring."""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.interpolate import CubicSpline, RectBivariateSpline


def half(path):
    data = np.genfromtxt(path, names=True, delimiter=',')
    return data[data['fraction'] == .5]


def section_curves(data):
    """Display only. Use a common interior point for the fills, coordinates in mm."""
    with np.load(data/'r342/paths.npz') as saved:
        loop = saved['loops_m'][-1, 1]*1000
        origin = saved['markers_m'][-1, 1]*1000
    with np.load(data/'ring-evolution/n16_L80_s4_fields.npz') as saved:
        w = RectBivariateSpline(1000*saved['r_m'], 1000*saved['z_m'],
                                saved['fields'][-1, 2], kx=5, ky=5)
    level = half(data/'r340/series.csv')['level_s'][-1]
    relative = loop-origin
    angles = np.unwrap(np.arctan2(relative[:, 1], relative[:, 0]))
    radii = np.linalg.norm(relative, axis=1)
    t = np.linspace(0., 2*np.pi, 2049)
    m = CubicSpline(np.r_[angles, angles[0]+2*np.pi], np.r_[radii, radii[0]],
                    bc_type='periodic')(t)
    rays = np.column_stack((np.cos(t), np.sin(t)))
    lo, hi = np.zeros_like(t), np.full_like(t, 3.)
    for _ in range(32):
        mid = .5*(lo+hi)
        inside = w.ev(*(origin+rays*mid[:, None]).T) > level
        lo, hi = np.where(inside, mid, lo), np.where(inside, hi, mid)
    return [origin+radius[:, None]*rays for radius in [m, hi, np.minimum(m, hi)]]


def plot(folder, destination):
    history = half(folder/'series.csv')
    time = 1000*history['time_s']
    material, fixed, shared = section_curves(Path('docs/physics-first'))
    roots = half(folder/'crossings.csv')
    roots = roots[roots['frame'] == 40]
    ink, muted, orange, teal = '#132f48', '#476079', '#b54415', '#006e69'
    fig = plt.figure(figsize=(12.8, 6.35))
    fig.text(.048, .912, 'How much of the original water is still inside?', fontsize=21,
             weight='bold', color=ink)
    fig.text(.048, .845, 'At release we mark the water holding half the ring’s circulation. '
             'At each later time we trace a contour enclosing that same circulation.',
             fontsize=11.5, color=muted)
    ax = fig.add_axes([.077, .210, .28, .55])
    chart = fig.add_axes([.462, .210, .35, .55])
    title = dict(loc='left', fontsize=13, weight='bold', color=ink, pad=12)
    ax.set_title('Ring cross section at 20 ms', **title)
    for points, color in ((material, '#e57740'), (fixed, '#18a99b'), (shared, '#dce8f3')):
        ax.fill(*points.T, color=color, lw=0)
    ax.plot(*material.T, color=orange, lw=1.45, ls=(0, (4, 2)))
    ax.plot(*fixed.T, color=teal, lw=1.45)
    ax.scatter(1000*roots['r_m'], 1000*roots['z_m'], s=34, c=ink, edgecolor='white', zorder=5)
    ax.set(aspect='equal', xlim=(12.75, 17.05), ylim=(-.65, 3.65),
           xticks=range(13, 18), yticks=range(4))
    ax.set_xlabel('Distance from ring axis (mm)', color=muted, labelpad=7)
    ax.set_ylabel('Axial position (mm)', color=muted, labelpad=7)
    ax.text(14.93, 1.72, f"{100+history['retained_change'][-1]:.2f}%", color=ink,
            weight='bold', fontsize=19, ha='center')
    ax.text(14.93, 1.36, 'of the marked water\nremains inside', linespacing=1.4,
            ha='center', va='center', color=ink, fontsize=11)
    chart.set_title('Water on opposite sides of the contour', **title)
    chart.set(xlim=(0, 20.3), ylim=(0, 10.1), xticks=range(0, 21, 5),
              yticks=range(0, 11, 2), yticklabels=[f'{x}%' for x in range(0, 11, 2)])
    chart.set_xlabel('Time (ms)', color=muted, labelpad=7)
    chart.grid(axis='y', color='#dce5ed')
    chart.set_axisbelow(True)
    for axis in (ax, chart):
        axis.spines[:].set_visible(False)
        axis.tick_params(length=0, colors=muted, pad=6)
    for key, color, style, label, shift in (
            ('other', teal, '-', 'of the water inside\nstarted outside', .2),
            ('outside', orange, (0, (4, 2)), 'of the marked water\nis now outside', -.35)):
        value, error = history[key], history[key+'_error']
        chart.fill_between(time, value-error, value+error, color=color, alpha=.18, lw=0)
        chart.plot(time, value, color=color, lw=2.3, ls=style)
        chart.scatter(20, value[-1], color=color, s=24)
        chart.text(20.85, value[-1]+shift, f'{value[-1]:.2f}%\n{label}', fontsize=10.5,
                   weight='bold', color=color, va='center', linespacing=1.25)
    fig.text(.048, .045, 'The dashed line follows the marked water. The solid line follows '
             'half the original circulation. Dots mark the two crossings.', fontsize=11,
             color=ink)
    fig.savefig(destination, dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
