"""Illustrate the difference between following water and following circulation."""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
from scipy.interpolate import RectBivariateSpline


def plot(folder: Path, destination: Path):
    data = Path('docs/physics-first')
    series = np.genfromtxt(folder/'series.csv', delimiter=',', names=True)
    half = series[series['fraction'] == .5]
    time = 1000*half['time_s']
    old = np.genfromtxt(data/'r340/series.csv', delimiter=',', names=True)
    level = old[old['fraction'] == .5][-1]['level_s']
    with np.load(folder/'paths.npz') as paths:
        loop = 1000*paths['loops_m'][-1, 1]
        loop = np.vstack((loop, loop[0]))
    with np.load(data/'ring-evolution/n16_L80_s4_fields.npz') as archive:
        omega = RectBivariateSpline(1000*archive['r_m'], 1000*archive['z_m'],
                                    archive['fields'][-1, 2], kx=5, ky=5)
    ink, muted, teal, rust = '#142f47', '#486075', '#00776f', '#b1461b'
    fig = plt.figure(figsize=(12.8, 6.4))
    fig.text(.042, .92, 'How much circulation stayed with the same water?',
             fontsize=20, weight='bold', color=ink)
    retained = 100+half['circulation'][-1]
    fig.text(.042, .853, f'The water that started with half the ring’s circulation '
             f'retained {retained:.3f}% of its own starting value after 20 milliseconds.',
             color=muted, fontsize=12)
    section = fig.add_axes([.065, .21, .275, .55])
    history = fig.add_axes([.477, .21, .375, .55])
    title = dict(loc='left', fontsize=12.5, weight='bold', color=ink, pad=10)
    section.set_title('Ring cross section at 20 ms', **title)
    r, z = np.linspace(12.7, 17.3, 601), np.linspace(-.8, 3.8, 601)
    w = omega(r, z).T
    palette = LinearSegmentedColormap.from_list('core', ['#ffffff', '#eff3f7', '#c1d7e7', '#759aba'])
    section.pcolormesh(r, z, w, cmap=palette, shading='gouraud', vmin=0, vmax=290)
    section.contour(r, z, w, levels=[level], colors=teal, linewidths=2.5)
    section.plot(*loop.T, color='white', lw=4)
    section.plot(*loop.T, color=ink, lw=2.1, ls=(0, (4, 2)))
    section.set(aspect='equal', xticks=range(13, 18), yticks=range(4))
    section.set_ylabel('Axial position (mm)', color=muted)
    section.set_xlabel('Distance from ring axis (mm)', color=muted, labelpad=6)
    section.text(15, 1.45, 'Stronger\nrotation', ha='center', va='center', fontsize=10, color=ink,
                 weight='bold')
    history.set_title('Change since release (%)', **title)
    history.set(xlim=(0, 20.25), xticks=range(0, 21, 5), ylim=(-1.55, 1.55),
                yticks=np.arange(-1.5, 1.51, .5))
    history.grid(axis='y', color='#dbe4eb')
    history.set_axisbelow(True)
    history.axhline(0, lw=1, color=muted)
    history.set_xlabel('Time (ms)', color=muted, labelpad=6)
    for axis in (section, history):
        axis.spines[:].set_visible(False)
        axis.tick_params(length=0, colors=muted, pad=6)
    for key, label, color, style in (
            ('fixed', 'Area at fixed\ncirculation', teal, '-'),
            ('area', 'Area of the\nsame water', ink, (0, (4, 2))),
            ('circulation', 'Circulation in\nthat water', rust, '-')):
        values = half[key]
        history.plot(time, values, color=color, lw=2.5, ls=style)
        history.text(20.7, values[-1], f'{label}\n{values[-1]:+.3f}%'.replace('-', '−'),
                     va='center', fontsize=10.5, color=color, weight='bold')
    for key, color in [('flow', ink), ('viscous', rust)]:
        history.scatter(time[5::5], half[key][5::5], s=30, facecolor='white',
                        edgecolor=color, linewidth=1.4, clip_on=False, zorder=4)
    fig.text(.042, .056, 'The two boundaries started together. Open circles show independent '
             'checks from water motion and viscous transport.', fontsize=11, color=ink)
    fig.savefig(destination, dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
