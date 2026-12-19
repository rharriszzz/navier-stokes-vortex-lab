"""Illustrate a saved ring section and its whole-section measurements.

From the repository root, run python3 -m physics_first.plot_ring_overview OUTPUT.png
with NumPy and Matplotlib. No time integration or measurement of a cropped field.
"""
import argparse
import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np

ROOT = Path(__file__).resolve().parents[1] / 'docs/physics-first'
CASE = 'n16_L80_s4'
NAVY, PALE = '#082137', '#bad6e3'
METRICS = ('minor_m', 'major_m', 'aeff_m2')


def changes():
    """Compare the 41 samples with the published endpoint and sensitivity checks."""
    reference = json.loads((ROOT/'r291/ring_summary.json').read_text())
    with (ROOT/f'r291/sections/{CASE}.csv').open() as source:
        rows = [row for row in csv.DictReader(source) if row['definition'] == 'whole']
    for metric in METRICS:
        samples = [row for row in rows if row['metric'] == metric]
        t, value = (np.array([float(row[key]) for row in samples])
                    for key in ('time_s', 'value_SI'))
        y = 100*(value/value[0]-1)
        if (not np.allclose(t*1000, np.arange(41)/2) or
                abs(y[-1]-reference[metric]['water_pct']) > 1.e-9 or
                not reference[metric]['last_three_quarter_signal']):
            raise ValueError(f'check {metric} against the archived whole section')
        yield y[-1]


def ring(ax):
    """Sweep the last axisymmetric vorticity field through 270° for a cutaway."""
    with np.load(ROOT/f'ring-evolution/{CASE}_fields.npz') as data:
        if data['t_s'][-1] != .020:
            raise ValueError('expected the 20 ms frame')
        omega = data['fields'][-1, list(data['names']).index('omega_s_inv')]
        radius, height = data['r_m']*1000, data['z_m']*1000
    height -= height[np.unravel_index(omega.argmax(), omega.shape)[1]]
    field = omega.T/omega.max()
    # At 10% of the sampled peak the entire contour fits in the saved patch.
    line = ax.contour(radius, height, field, levels=[.1])
    paths = line.allsegs[0]
    line.remove()
    if len(paths) != 1 or not np.array_equal(paths[0][0], paths[0][-1]):
        raise ValueError('expected one closed contour')
    # Project only the visible surface. Use the contour normal for shading.
    # Equal arc-length sampling avoids bias from uneven contour vertices.
    path = paths[0]
    length = np.r_[0., np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    distance = np.linspace(0, length[-1], 192, endpoint=False)
    points = np.column_stack([np.interp(distance, length, u) for u in path.T])
    r, z = points.T
    if np.sum(r*np.roll(z, -1)-z*np.roll(r, -1)) < 0:
        points = points[::-1]
    r, z = points.T
    elevation = np.deg2rad(24)
    c, s = np.cos(elevation), np.sin(elevation)
    theta = np.deg2rad(np.linspace(-45, 225, 541))[:, None]
    x = r*np.cos(theta)
    y = r*np.sin(theta)*s+z*c
    dr, dz = (np.roll(points, -3, axis=0)-np.roll(points, 3, axis=0)).T
    nr, nz = dz/np.hypot(dr, dz), -dr/np.hypot(dr, dz)
    view = -c*nr*np.sin(theta)+s*nz
    light = -.42*nr*np.cos(theta)-.36*nr*np.sin(theta)+.83*nz
    shade = .20+.59*np.maximum(light, 0)+.16*np.maximum(0, 1-view)**4+.12*view
    surface = LinearSegmentedColormap.from_list('surface', ['#051a31', '#0b456a',
                                                            '#0e889e', '#39c8c0', '#abf5df'])
    # Triangulate the closed section along the arc, leaving the front quarter open.
    i = np.arange(x.size).reshape(x.shape)[:-1]
    j = np.roll(i, -1, axis=1)
    a, b = i+r.size, j+r.size
    triangles = np.stack([np.stack(t, axis=-1) for t in ((i, j, a), (a, j, b))]).reshape(-1, 3)
    visible = view.ravel()[triangles].mean(axis=1) > 0
    ax.tripcolor(x.ravel(), y.ravel(), triangles[visible], shade.ravel(), shading='gouraud',
                 cmap=surface, vmin=0, vmax=1)
    for index in range(18, len(theta)-1, 18):
        ax.plot(np.where(view[index] > 0, x[index], np.nan), y[index],
                color='#defaf9', lw=.8, alpha=.48)
    core = LinearSegmentedColormap.from_list('core', ['#0b3858', '#008f9e', '#5ee8cc',
                                                       '#ffe096', '#ff9b4a'])
    for side in (1, -1):
        x = side*radius[None, :]/np.sqrt(2)
        y = -radius[None, :]*s/np.sqrt(2)+height[:, None]*c
        x = np.broadcast_to(x, y.shape)
        ax.contourf(x, y, field, levels=np.linspace(.1, 1, 121), cmap=core, zorder=3)
        ax.contour(x, y, field, levels=[.1, .4, .7], colors='white',
                   linewidths=[1.4, .7, .7], alpha=.9, zorder=4)
    ax.set(xlim=(-20, 20), ylim=(-9.2, 10.6), aspect='equal')
    ax.set_axis_off()


def plot(output, dpi):
    fig = plt.figure(figsize=(10, 6.25), facecolor=NAVY)
    fig.text(.5, .895, 'One vortex ring after 20 milliseconds', ha='center',
             color='white', size=24, weight='bold')
    ring(fig.add_axes([.01, .32, .98, .54]))
    fig.text(.5, .265, 'Change in the core since release', color=PALE, ha='center', size=16)
    for i, (change, label, color) in enumerate(zip(changes(),
            ('Minor width', 'Major width', 'Effective area'),
            ('#ffad78', '#61e8d4', '#61e8d4'), strict=True)):
        center = (i+0.5)/3
        fig.text(center, .165, f'{change:+.2f}%'.replace('-', '−'),
                 ha='center', color=color, size=24, weight='bold')
        fig.text(center, .090, label, ha='center', color='white', size=15)
    fig.savefig(output, dpi=dpi)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--preview', action='store_true', help='400 × 250 card preview')
    args = parser.parse_args()
    plot(args.output, 40 if args.preview else 160)
