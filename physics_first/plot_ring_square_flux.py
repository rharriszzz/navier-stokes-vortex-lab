"""Illustrate the two smooth R439 examples on the measured facing square."""
import argparse
import csv
from fractions import Fraction
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np

from .plot_ring_map import INK, MUTED, RED, TEAL

GRID = '#BDD0D7'
LIGHT = '#E3F3F0'
WARM = '#FCE9DF'
BLUE = '#296788'


def table(folder, name):
    with (folder/(name+'.csv')).open(newline='') as stream:
        return list(csv.DictReader(stream))


def facing(folder):
    rows = [r for r in table(folder, 'geometry') if r['side'] == 'facing' and r['origin'] == 'peak']
    if len(rows) != 65 or any(int(r['sign']) != 1 for r in rows):
        raise ValueError('facing outline')
    peak = np.array([float(rows[0][a+'_mm']) for a in 'xz'])
    coeff = np.array([complex(float(r['real']), float(r['imag'])) for r in rows])

    def path(t):
        z = np.exp(1j*t)
        r = np.polynomial.polynomial.polyval(z, coeff).real
        dr = np.polynomial.polynomial.polyval(z, 1j*np.arange(len(coeff))*coeff).real
        ray = np.column_stack((z.real, -z.imag))
        tangent = ray*dr[:, None]+ray[:, ::-1]*[1, -1]*r[:, None]
        return peak+ray*r[:, None], tangent

    return peak, path


def coordinates(row):
    return np.array([float(Fraction(row[a+'_mm'])) for a in 'xz'])


def outline(ax, folder, path, cell):
    records = [r for r in table(folder, 'support') if r['side'] == 'facing' and r['origin'] == 'peak']
    axes = [np.linspace(float(r['first']), float(r['last']), int(r['nodes'])) for r in records]
    x, z = axes
    arcs = [r for r in table(folder, 'arcs') if r['side'] == 'facing' and r['origin'] == 'peak']
    if len(arcs) != 27 or (len(x), len(z)) != (10, 11):
        raise ValueError('support')
    for a, b in {tuple(coordinates(r)) for r in arcs}:
        ax.add_patch(Rectangle((a-.25, b-.25), .5, .5, fc=LIGHT, ec='none'))
    for a in np.r_[x-.25, x[-1]+.25]:
        ax.plot([a, a], [z[0]-.25, z[-1]+.25], c=GRID, lw=.85)
    for b in np.r_[z-.25, z[-1]+.25]:
        ax.plot([x[0]-.25, x[-1]+.25], [b, b], c=GRID, lw=.85)
    p, _ = path(np.linspace(0, 2*np.pi, 1025))
    ax.plot(*p.T, lw=2, c=INK)
    cuts, _ = path(np.array([float(Fraction(r['stop'])) for r in arcs[:-1]]))
    ax.scatter(*cuts.T, s=22, c=TEAL, ec='white', lw=.7, zorder=5)
    ax.add_patch(Rectangle(cell-.25, .5, .5, fc=WARM, ec='none', zorder=1.5))
    ax.add_patch(Rectangle(cell-.25, .5, .5, fc='none', ec=RED, lw=1.8, zorder=4))
    for v, name in [((.94, 0.), 'x'), ((0., .94), 'z')]:
        anchor = np.array([x[4], z[5]])-.15
        tip = anchor+v
        ax.annotate('', tip, anchor, arrowprops=dict(arrowstyle='->', color=MUTED, lw=1.2))
        ax.text(*(tip+np.array(v)*.18), name, ha='center', va='center', color=MUTED, fontsize=10)
    ax.set_xlim(x.mean()-2.84, x.mean()+2.84)
    ax.set_ylim(z.mean()-2.84, z.mean()+2.84)


def smoothed(t):
    # Coordinates in units of h and b. The proof uses the exact convolutions.
    y = np.linspace(-1, 1, 257)[1:-1]
    kernel = np.exp(-1/(1-y*y))
    kernel /= kernel.sum()
    delta = t[..., None]-y/32
    p = np.abs(delta)
    v = np.interp(p, [0., 1/16, 11/16, 1.], [1., 1., -.8, 0.])
    f = np.where(p <= 1/16, p, np.where(p < 11/16, p-36/25*(p-1/16)**2,
                                         32/25*np.maximum(1-p, 0)**2))
    q = np.where(p < .5, 1-2*p**2, 2*np.maximum(1-p, 0)**2)
    dq = np.where(p < .5, -4*p, -4*np.maximum(1-p, 0))
    return (np.sign(delta)*f) @ kernel, v @ kernel, q @ kernel, (np.sign(delta)*dq) @ kernel


def arrows(ax, x, z, u, v, size):
    ax.quiver(x, z, u, v, pivot='middle', angles='xy', scale_units='xy', scale=1/size,
              width=.0066, minlength=.2, headlength=3.6, headaxislength=3.4, headwidth=3.3,
              color=BLUE, edgecolor='white', linewidth=.17, zorder=4)


def square(ax, cell, path, peak, row, local):
    ax.add_patch(Rectangle(cell-.25, .5, .5, fc='white', ec=RED, lw=1.65))
    p, tangent = path(np.pi+np.linspace(-.21, .21, 4097))
    if local:
        ds = np.linalg.norm(np.diff(p, axis=0), axis=1)
        length = np.r_[0, np.cumsum(ds)]
        length -= length[len(ds)//2]
        t = tangent/np.linalg.norm(tangent, axis=1)[:, None]
        n = t[:, ::-1]*[-1, 1]
        kappa = np.sum(np.gradient(n, length, axis=0)*t, axis=1)
        a, b = (float(Fraction(row[key])) for key in ('half_normal', 'half_arc'))
        mask = np.abs(length) <= b
        band = np.concatenate([(p+a*n)[mask], (p-a*n)[mask][::-1]])
        ax.fill(*band.T, facecolor=LIGHT, edgecolor=TEAL, lw=1., linestyle=(0, (3, 2)))
        offsets = np.linspace(-.16, .16, 9)
        s = np.linspace(-.125, .125, 9)
        i = np.searchsorted(length, s)
        loc = p[i, None]+offsets[None, :, None]*n[i, None]
        f, df, _, _ = smoothed(offsets/.19)
        _, _, q, dq = smoothed(length[i]/.16)
        metric = 1+kappa[i, None]*offsets
        normal = q[:, None]*df
        along = (.19/.16)*dq[:, None]*f/metric
        e = n[i, None]*normal[..., None]+t[i, None]*along[..., None]
        arrows(ax, *np.moveaxis(loc, -1, 0), *np.moveaxis(e, -1, 0), .038)
    else:
        x, z = np.meshgrid(*[center+np.arange(-6, 7)*.036 for center in cell])
        u, v = np.sin(4*np.pi*(x-peak[0])), np.sin(4*np.pi*(z-peak[1]))
        arrows(ax, x, z, u, v, .028)
    visible = np.all(np.abs(p-cell) <= .25, axis=1)
    if not np.allclose(p[visible][[0, -1], 1]-cell[1], [-.25, .25], atol=.0002):
        raise ValueError('incomplete outline in detail')
    ax.plot(*p[visible].T, lw=1.65, color=INK, zorder=3)
    ax.set_xlim(cell[0]-.258, cell[0]+.258)
    ax.set_ylim(cell[1]-.258, cell[1]+.258)


def plot(folder, destination):
    fig = plt.figure(figsize=(13.7, 8.85), facecolor='white')

    def label(x, y, text, size=11, color=INK, bold=False, align='left'):
        fig.text(x, y, text, fontsize=size, color=color, ha=align, va='center',
                 weight='bold' if bold else 'normal')

    label(.043, .944, 'Identical square averages can hide different outward flows', 21, bold=True)
    label(.044, .888, '9 mm gap   •   Two fixed outlines, each enclosing half the initial circulation'
          '   •   All 220 modeled velocity averages stay the same', 11.6, MUTED)
    peak, path = facing(folder)
    record, = table(folder, 'local')
    cell = coordinates(record)
    panels = [
        ('The facing outline', '26 crossings of square edges', 'Each square is 0.500 mm wide.'),
        ('Inside the marked square', 'A local change vanishes near the edges', 'Only a short arc carries extra flow.'),
        ('The same square with a wave', 'One period fits across each side', 'The far patch gets the opposite sign.'),
    ]
    for i, (title, sub, bottom) in enumerate(panels):
        mid = .185+i*.315
        label(mid, .808, title, 13.3, INK, True, 'center')
        label(mid, .768, sub, 10.5, MUTED, align='center')
        ax = fig.add_axes([mid-.123, .402, .246, .344])
        ax.set_aspect('equal')
        ax.set_axis_off()
        if i:
            square(ax, cell, path, peak, record, i == 1)
        else:
            outline(ax, folder, path, cell)
        label(mid, .368, bottom, 10.7, MUTED, align='center')
    fig.add_artist(plt.Line2D([.044, .956], [.327]*2, color=GRID, lw=1))
    limits = {r['kind']: r for r in table(folder, 'decisions') if r['side'] == 'lower'}
    room = float(Fraction(limits['mean']['room']))
    label(.044, .281, 'Slope bound on the difference between fields (s⁻¹)', 13.3, INK, True)
    label(.954, .281, f'Smaller margin   {room:.5f} percentage points', 11, MUTED, align='right')
    ax = fig.add_axes([.061, .115, .876, .120])
    ax.set_xscale('log')
    ax.set_xlim(.0001, 2)
    ax.set_ylim(0., 1)
    ax.set_axis_off()
    a, b, c = (float(limits[k]['slope_s']) for k in ('mean', 'wave', 'arc'))
    for left, right, color, title, ink in [
        (1e-4, a, LIGHT, 'Protected', TEAL),
        (a, b, '#EEF1F4', 'Unresolved', MUTED),
        (b, 2, WARM, 'The wave can use up the margin', RED),
    ]:
        ax.axvspan(left, right, ymin=.259, ymax=.655, color=color, lw=0)
        ax.text(np.sqrt(left*right), .457, title, color=ink, ha='center', va='center',
                fontsize=11.1, weight='bold')
    for x, key, name, color in [(a, 'mean', 'Bound', TEAL), (b, 'wave', 'Wave', RED),
                                (c, 'arc', 'Local arc', RED)]:
        ax.vlines(x, .26, .80, colors=color, lw=1.35)
        ax.scatter(x, .655, s=33, color=color, zorder=5, linewidth=.75, edgecolor='white')
        ax.text(x, .88, f'{name}   {limits[key]["slope_s"]}', ha='center', va='bottom',
                fontsize=10.1, color=color, weight='bold')
    for x in [1e-4, .001, .01, .1, 1]:
        ax.vlines(x, .19, .26, color=MUTED, lw=.8)
        ax.text(x, .098, f'{x:g}', ha='center', va='top', fontsize=10, color=MUTED)
    label(.044, .05, 'Arrows show velocity changes on separate scales. The slope bound must come '
          'from independent evidence. The tank value is unknown.', 10.6, MUTED)
    fig.savefig(destination, dpi=150, metadata={'Software': 'navier-stokes-vortex-lab'})
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
