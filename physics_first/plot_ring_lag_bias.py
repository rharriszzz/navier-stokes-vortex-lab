"""R437. One shared correction and the decisions it can protect in Narrow B."""
import argparse
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from .plot_ring_map import INK, MUTED, RED, TEAL
from .plot_ring_remainder import read
from .ring_lag_bias_audit import compare
from .ring_lag_bias_cases import scenarios

LINE = '#d3dfe4'
PALE = '#e4f2ee'
PINK = '#fcece5'
E, B = F('.010'), F('.015')
PIN = 'B-middle@1/100'
LOOSE = 'B-interval-ends@1/100'
ROWS = ((PIN, 'shared'), (PIN, 'separate'), (LOOSE, 'shared'))


def evidence(folder):
    """Read the archived assignments, signed results and exact affine pieces."""
    cases = {n: (h, k, r, c, e, t) for n, _, h, k, r, c, e, t in scenarios() if n in (PIN, LOOSE)}
    site, = (r for r in read(folder, 'scopes') if r['case'] == 'all'
             and (r['problem'], r['measurement'], r['horizontal']) == ('pairs', 'combined', 'hidden'))
    results = {(r['scenario'], r['mode'], r['interval']): r for r in read(folder, 'by_map')
               if r['scope'] == site['scope']}
    decisions = {key: [] for key in ROWS}
    curves = {key: [] for key in ROWS}
    for r in read(folder, 'ranges'):
        key = r['scenario'], r['mode']
        if key in decisions:
            choice = results[*key, r['interval']]['least']
            if r['state'] != 'possible' or choice != r['signed']:
                raise ValueError('signed decision')
            decisions[key].append((F(r['lo']), F(r['hi']), r['left'] == '1', r['right'] == '1', choice))
    first = (F(0), E, True, True, '1')
    end = (E, 6*E, False, True, '4')
    if list(decisions.values()) != [[(F(0), 6*E, True, True, '1')], [first, end], [first, end]]:
        raise ValueError('decision contacts')
    for r in read(folder, 'profiles'):
        key = r['scenario'], r['mode']
        if key in curves:
            lo, hi, base, rate = (F(r[field]) for field in ('lo', 'hi', 'base', 'rate'))
            if r['attained'] != '1':
                raise ValueError('missing contact')
            curves[key].append((lo, hi, base+lo*rate, base+hi*rate))
    if not all(y == 2*E for key in (ROWS[0], ROWS[2]) for q in curves[key] for y in q[2:]):
        raise ValueError('common motion')
    for key in ROWS:
        parts = curves[key]
        if parts[0][0] != 0 or parts[-1][1] != 6*E:
            raise ValueError('incomplete domain')
    h, k, r, c, e, t = cases[PIN]
    if not (k == 6*E and r == 3*E and c == (0,)*5 and e == E):
        raise ValueError('changed calibration')
    probe, = (row for row in read(folder, 'summary') if row['scenario'] == PIN
              and row['mode'] == 'separate' and F(row['beta']) == B)

    def select(table):
        return [row for row in read(folder, table) if row['scenario'] == PIN
                and row['sample'] == probe['sample'] and row['mode'] == 'separate' and row['tile'] == '4']

    piece, = select('pieces')
    case = compare(*cases[PIN])
    other = case['separate']
    path = [F(row['zero']) for row in select('assignments')]
    fit = other.model.realize(F(piece['minus']), F(piece['plus']), B, zeros=path)
    if (1425 not in other.tiles[3].masks[1] or case['shared'].cuts[3] is not None
            or path != [0, 0, F('.02375'), 0, 0] or fit.corrections != (0, 0, B, 0, 0)):
        raise ValueError('extra match')
    intervals = [(max(-B, z-E), min(B, z+E)) for z in (path[0], path[2])]
    if intervals[1][0]-intervals[0][1] != F('.00375'):
        raise ValueError('gap between intervals')
    return path, intervals, decisions, curves


def plot(folder, destination):
    path, intervals, decisions, curves = evidence(folder)
    fig = plt.figure(figsize=(13.6, 11.6), facecolor='white')

    def text(x, y, words, size=12, color=INK, bold=False, ha='left'):
        fig.text(x, y, words, ha=ha, va='center', fontsize=size, color=color,
                 weight='bold' if bold else 'normal', fontfamily='DejaVu Sans')

    def line(x, y, u, v, color=LINE, width=1, **kw):
        fig.add_artist(Line2D((x, u), (y, v), transform=fig.transFigure, color=color,
                              lw=width, solid_capstyle='butt', **kw))

    def dot(x, y, color, size=9):
        line(x, y, x, y, color, 0, marker='o', ms=size, mfc=color, mec='white', mew=1.25, zorder=6)

    def shade(x, y, w, h, color):
        fig.add_artist(Rectangle((x, y), w, h, fc=color, ec='none',
                                 transform=fig.transFigure, zorder=0))

    text(.047, .961, 'One shared correction can save three counts', 24, INK, True)
    text(.048, .922, 'Modeled Narrow B   /   Positions and both signed circulation changes   /   All five zero readings are 0 ± 0.010 µm',
         12.2, MUTED)
    line(.048, .896, .952, .896)
    text(.048, .862, 'Why the extra match needs different corrections', 16, INK, True)
    text(.048, .828, 'At β = 0.015 µm, separate corrections allow this match. The raw endpoints at checks 1 and 5 fix the zero at 0.',
         12.1, MUTED)

    def pos(i):
        return .087+.080*i

    def height(z):
        return .655+float(z)*4.5

    text(.048, .781, 'Zero positions in one match (µm)', 12.6, INK, True)
    line(.064, height(2*E), .43, height(2*E), RED, 1.1, ls='--')
    text(.066, .726, '+0.020 threshold', 10.7, RED)
    line(.064, .655, .43, .655)
    text(.047, .655, '0', 10.8, MUTED)
    for i, z in enumerate(path):
        dot(pos(i), height(z), RED if z else TEAL, 10.5)
        text(pos(i), .63, str(i+1), 11, INK, True, 'center')
    text(pos(2)+.016, height(path[2]), '+0.02375', 11.1, RED, True)
    text(.247, .605, 'Check number', 11, MUTED, ha='center')
    line(.463, .61, .463, .79)

    def place(x):
        return .79+float(x)*10.2

    text(.496, .781, 'Corrections allowed at each check (µm)', 12.6, INK, True)
    shade(place(E), .652, place(intervals[1][0])-place(E), .087, PINK)
    line(place(0), .65, place(0), .741)
    for (lo, hi), y, label, color in zip(intervals, (.724, .667),
            ('1, 2, 4, 5', '3'), (TEAL, RED), strict=True):
        text(.497, y, label, 11.3, color, True)
        line(place(lo), y, place(hi), y, color, 4)
        dot(place(lo), y, color, 8)
        dot(place(hi), y, color, 8)
    text(place(-E), .699, '−0.010', 10.7, TEAL, True, 'center')
    text(place(E)-.005, .699, '+0.010', 10.7, TEAL, True, 'right')
    text(place(B), .642, '+0.01375 to +0.015', 10.7, RED, True, 'right')
    text(.497, .605, 'The intervals miss by 0.00375 µm.', 11.6, INK, True)
    line(.048, .575, .952, .575)

    text(.048, .54, 'How many counts guarantee separation?', 16, INK, True)
    text(.048, .505, 'Only a zero above +0.020 µm at check 3 can spoil the one-count guarantee. A filled dot gives the answer at equality.',
         12, MUTED)

    def x(b):
        return .372+float(b)*9.30

    labels = ('One correction, pinned ends', 'Separate corrections, pinned ends', 'One correction, ends within ±0.010 µm')
    for i, (key, label) in enumerate(zip(ROWS, labels, strict=True)):
        y = .461-i*.045
        text(.048, y, label, 11.5, INK, i == 0)
        for a, b, left, right, n in decisions[key]:
            color = TEAL if n == '1' else RED
            shade(x(a), y-.0155, x(b)-x(a), .031, PALE if n == '1' else PINK)
            text(x((a+b)/2), y, '1' if b == E else n+(' count' if n == '1' else ' counts'),
                 11.5, color, True, 'center')
            if right and b == E:
                dot(x(b), y, color, 8.2)
    for j in range(7):
        xx = x(E*j)
        text(xx, .333, f'{j/100:.2f}' if j else '0', 10.8, MUTED, ha='center')
    text(.65, .304, 'Correction bound β (µm)', 11.4, INK, ha='center')
    line(.048, .28, .952, .28)
    text(.048, .245, 'The same motion limit can give different answers', 16, INK, True)
    text(.048, .207, 'Largest possible change between', 11.8, MUTED)
    text(.048, .183, 'successive checks (µm)', 11.8, MUTED)
    text(.048, .131, 'The two shared cases both stop', 11.7, INK)
    text(.048, .107, 'at 0.020 µm. The raw endpoints', 11.7, INK)
    text(.048, .083, 'decide how far all readings can', 11.7, INK)
    text(.048, .059, 'move together.', 11.7, INK)

    def y(d):
        return .069+float(d)*2.38

    for j in range(0, 7, 2):
        yy = y(j*E)
        line(x(0), yy, x(6*E), yy)
        text(x(0)-.014, yy, f'{j/100:.2f}' if j else '0', 10.6, MUTED, ha='right')
    for j in range(7):
        xx = x(E*j)
        text(xx, .047, f'{j/100:.2f}' if j else '0', 10.6, MUTED, ha='center')
    for key, color in ((ROWS[1], RED), (ROWS[0], TEAL)):
        for lo, hi, a, b in curves[key]:
            line(x(lo), y(a), x(hi), y(b), color, 2.7)
        dot(x(6*E), y(curves[key][-1][-1]), color)
    dot(x(0), y(2*E), INK)
    text(x(6*E)-.012, y(6*E)-.018, 'Separate corrections', 11.4, RED, True, 'right')
    text(x(6*E)-.012, y(2*E)+.018, 'One correction, either set of endpoints', 11.4, TEAL, True, 'right')
    text(.65, .021, 'Correction bound β (µm)', 11.4, INK, ha='center')

    fig.savefig(destination, dpi=128, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
