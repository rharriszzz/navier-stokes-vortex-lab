"""R344 release rim and directional area rates from the archived half-circulation data."""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.interpolate import CubicSpline


def half(folder, name):
    with (folder/(name+'.csv')).open() as stream:
        return [r for r in csv.DictReader(stream) if r['fraction'] == '0.5'
                and r.get('origin', 'peak') == 'peak' and r.get('method', 'Fourier') == 'Fourier']


def plot(folder, destination):
    ink, slate, teal, rust = '#132f48', '#475f74', '#00776e', '#b74615'
    fig = plt.figure(figsize=(13.2, 6.4))
    fig.text(.045, .912, 'A shrinking contour can still take in water', color=ink,
             fontsize=22, weight='bold')
    fig.text(.045, .845, 'The contour encloses half the original circulation. '
             'At release we mark all the water inside and compare the motion of the two boundaries.',
             fontsize=11.6, color=slate)
    title = dict(color=ink, weight='bold', fontsize=13)
    fig.text(.045, .745, 'Where water enters and leaves at 8 mm', **title)
    fig.text(.45, .745, 'Initial area rates (mm²/s)', **title)
    ax = fig.add_axes([.03, .169, .36, .54])
    ax.set_aspect('equal')
    ax.axis('off')

    def eight(name, key):
        return np.array([float(r[key]) for r in half(folder, name)
                         if r['gap_mm'] == '8.0' and r['case'] == 'pair'])

    angles = eight('profiles', 'angle_rad')
    points = np.array([eight('profiles', key) for key in ('x_mm', 'z_mm')]).T
    points -= points.mean(axis=0)
    curve = CubicSpline(np.r_[angles, 2*np.pi], np.vstack((points, points[0])),
                        bc_type='periodic')
    roots = eight('crossings', 'angle_rad')
    ax.fill(*points.T, color='#e7f0f7', lw=0)
    for lo, hi, color in ((roots[0], roots[1], rust), (roots[1], roots[0]+2*np.pi, teal)):
        ax.plot(*curve(np.linspace(lo, hi, 300)).T, color=color, lw=3)
    ax.scatter(*curve(roots).T, s=45, c=ink, edgecolor='white', zorder=5)
    ax.text(.04, .08, 'Marked\nwater', color=ink, ha='center', va='center', weight='bold',
            fontsize=14, linespacing=1.18)
    # Show the normal motion of the contour in the fluid frame. Direction is
    # reversed for the motion of water as seen from the contour.
    tangent = curve(angles, 1)
    normal = np.stack((-tangent[:, 1], tangent[:, 0]), axis=1)
    normal /= np.linalg.norm(normal, axis=1)[:, None]
    speed = eight('profiles', 'relative_mm_s')
    for p, n, v in zip(points[::5], normal[::5], speed[::5]):
        if abs(v) < 3.5:
            continue
        ax.annotate('', xy=p+.049*v*n, xytext=p, arrowprops=dict(
            arrowstyle='-|>', mutation_scale=11, color=teal if v > 0 else rust,
            lw=1.6, shrinkA=1, shrinkB=0))
    ax.set(xlim=(-2.85, 3.35), ylim=(-2.05, 2.64))
    ax.text(-2.71, 2.06, 'Water enters', color=teal, weight='bold', fontsize=11.5)
    ax.text(.74, -1.86, 'Water leaves', color=rust, weight='bold', fontsize=11.5)

    rates = {(r['case'], int(float(r['gap_mm']))): r for r in half(folder, 'rates')}
    chart = fig.add_axes([.45, .183, .516, .49])
    chart.set(xlim=(-69, 130), ylim=(-.58, 2.74))
    chart.axis('off')
    chart.plot([0, 0], [-.24, 2.24], lw=1.1, color='#aabecf', zorder=0)
    for x, label, color in [(-22, 'Leaves', rust), (26, 'Enters', teal),
                            (72, 'Net', ink), (99, 'Marked\nwater', ink), (124, 'Contour', ink)]:
        chart.text(x, 2.5, label, color=color, fontsize=11, weight='bold',
                   ha='center', va='center')
    for k, (case, gap, label) in enumerate([('isolated', 8, 'Alone'), ('pair', 8, '8 mm'),
                                            ('pair', 9, '9 mm')]):
        y = 2-k
        row = rates[case, gap]
        chart.text(-69, y, label, color=ink, fontsize=11.5, va='center', weight='bold')
        for key, sign, color in [('exit', -1, rust), ('entry', 1, teal)]:
            value = float(row[key])
            chart.barh(y, sign*value, height=.39, color=color)
            chart.text(sign*value/2, y, f'{value:.2f}', color='white', fontsize=11,
                       weight='bold', ha='center', va='center')
        for x, key in ((72, 'net'), (99, 'water'), (124, 'fixed')):
            value = float(row[key])
            text = '≈ 0' if row['sign_'+key] == 'unresolved' else f'{value:+.2f}'.replace('-', '−')
            chart.text(x, y, text, color=ink, va='center', ha='center', fontsize=12,
                       weight='bold' if key == 'fixed' else 'normal')
        if y:
            chart.plot([-69, 130], [y-.5, y-.5], lw=.9, color='#d9e4ec')
    fig.text(.045, .112, 'Arrows show how the contour moves relative to the water. '
             'The two dots mark where that motion changes direction.', fontsize=11, color=slate)
    fig.text(.045, .05, 'Area inside the contour changes at the rate for the marked water '
             'plus the net rate of entry. These are rates in one cross section at release.',
             color=ink, fontsize=11)
    fig.savefig(destination, dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
