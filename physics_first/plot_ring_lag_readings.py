"""R436. Compare a feasible sequence with an extra match after summarizing it."""
import argparse
from fractions import Fraction as F
from itertools import pairwise
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from .plot_ring_map import INK, MUTED, RED, TEAL
from .plot_ring_remainder import read
from .ring_lag_readings_audit import compare
from .ring_lag_readings_cases import scenarios

LINE = '#d6e0e4'
PALE = '#e6f3f1'
COLORS = {'1': TEAL, '4': RED}
ROWS = (
    ('B-middle', 'readings', 'All five readings'),
    ('B-middle-only', 'readings', 'Just the middle reading'),
    ('B-middle-missing', 'readings', 'Omit the middle reading'),
    ('B-middle', 'sharp', 'Only the change limit'),
    ('B-open-limit', 'readings', 'Both readings'),
    ('B-open-limit', 'sharp', 'Keep the strict inequality'),
    ('B-open-limit', 'closed', 'Allow equality at the limit'),
    ('B-open-limit', 'intervals', 'Reading intervals alone'),
)


def evidence(folder):
    """Check the plotted ranges, exact decisions and both sequences against the tables."""
    cases = {n: (h, k, r, c, t) for n, h, k, r, c, t in scenarios()}
    site, = (r for r in read(folder, 'scopes') if r['case'] == 'all'
             and (r['problem'], r['measurement'], r['horizontal']) == ('pairs', 'combined', 'hidden'))
    results = {(r['scenario'], r['mode'], r['interval']): r for r in read(folder, 'by_map')
               if r['scope'] == site['scope']}
    limits = {(n, m): [] for n, m, _ in ROWS}
    for r in read(folder, 'ranges'):
        key = r['scenario'], r['mode']
        if key in limits:
            choice = results[*key, r['interval']]['least']
            if r['state'] != 'possible' or choice != r['signed'] or choice not in COLORS:
                raise ValueError('unexpected signed decision')
            limits[key].append((F(r['lo']), F(r['hi']), r['left'] == '1', r['right'] == '1', choice))
    for (n, _), parts in limits.items():
        if parts[0][0] or parts[-1][1] != 2*cases[n][2] or not parts[0][2] or not parts[-1][3]:
            raise ValueError('missing decision range')
        if any(a[1] != b[0] or a[3] == b[2] for a, b in pairwise(parts)):
            raise ValueError('incorrect boundary')
        if [s[-1] for s in parts] != (['4'] if n == 'B-middle-missing' else ['1', '4']):
            raise ValueError('unexpected count sequence')

    name = 'B-middle'
    e = F('.01')
    item, = (r for r in read(folder, 'motion') if r['scenario'] == name and F(r['error']) == e)
    if item['smallest'] != '>=0' or item['attained'] != '1' or F(item['largest']) != 2*e:
        raise ValueError('five-check extrema')

    def matching(table, **kw):
        return [r for r in read(folder, table) if r['scenario'] == name and r['sample'] == item['sample']
                and all(r[k] == v for k, v in kw.items())]

    check = compare(*cases[name])
    model = check['readings'].model
    if model.readings != (0,)*5 or model.kappa != 6*e or model.rho != 3*e:
        raise ValueError('five-check calibration')
    positions = matching('positions', pair='3')
    if max(F(q['hi']) for q in positions) != e:
        raise ValueError('check 3')
    fit, = matching('fits', end='largest')
    first = tuple(F(q['zero']) for q in matching('extremes', end='largest'))
    model.realize(F(fit['minus']), F(fit['plus']), e, zeros=first)
    extra, = matching('pieces', mode='sharp', tile='4')
    second = tuple(F(q['zero']) for q in matching('assignments', mode='sharp', tile='4'))
    loose = check['sharp']
    loose.sequence.realize(F(extra['minus']), F(extra['plus']), 2*e, zeros=second)
    if (1425 not in loose.tiles[3].masks[1] or extra['missed'] != '2 3 4'
            or F(extra['largest']) != 3*e/2 or second[2] != F('.0275')
            or max(abs(y-x) for x, y in pairwise(first)) != 2*e):
        raise ValueError('extra match')
    return limits, first, second


def plot(folder, destination):
    limits, first, second = evidence(folder)
    fig = plt.figure(figsize=(12.8, 11.2), facecolor='white')

    def text(x, y, words, size=12, color=INK, bold=False, ha='left'):
        fig.text(x, y, words, ha=ha, va='center', fontsize=size, color=color,
                 weight='bold' if bold else 'normal', fontfamily='DejaVu Sans')

    def line(x, y, u, v, color=LINE, width=1, **kw):
        fig.add_artist(Line2D((x, u), (y, v), transform=fig.transFigure, color=color,
                              lw=width, solid_capstyle='butt', **kw))

    def dot(x, y, color, size=9):
        line(x, y, x, y, color, 0, marker='o', ms=size, mfc=color, mec='white', mew=1.3, zorder=6)

    text(.046, .958, 'How zero readings can reduce four counts to one', 22.5, INK, True)
    text(.046, .916, 'Narrow B   /   Positions and both signed circulation changes   /   Hidden horizontal alignment',
         12.5, MUTED)
    line(.046, .887, .954, .887)
    text(.046, .851, 'Five checks read 0 ± 0.010 µm', 16, INK, True)
    text(.046, .813, 'A misleading match with one or two counts needs the zero at check 3 to exceed +0.020 µm.',
         12.1, MUTED)

    ax = fig.add_axes([.116, .563, .406, .21])
    ax.set(xlim=(.75, 5.25), ylim=(-.014, .033))
    ax.set_xticks(range(1, 6))
    ax.set_yticks([-.01, 0, .01, .02, .03], ['−0.010', '0', '+0.010', '+0.020', '+0.030'])
    ax.tick_params(length=0, labelsize=11, colors=MUTED, pad=8)
    ax.set_xlabel('Check number', labelpad=7, color=MUTED, fontsize=11.3)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.axhspan(-.01, .01, color=PALE)
    for level in (-.01, 0, .01, .03):
        ax.axhline(level, color=LINE, lw=1)
    ax.axhline(.02, color=INK, ls=(0, (4, 3)), lw=1.3)
    for path, color, marker, style in ((second, RED, 'D', '--'), (first, TEAL, 'o', '-')):
        ax.plot(range(1, 6), list(map(float, path)), color=color, ls=style, lw=2.2,
                marker=marker, ms=9 if marker == 'o' else 8, mec='white', mew=1.3)
    ax.get_xticklabels()[2].set_weight('bold')
    ax.get_xticklabels()[2].set_color(INK)

    text(.563, .759, 'With the readings', 13.8, TEAL, True)
    text(.563, .727, 'The shaded strip contains every allowed zero.', 11.6)
    text(.563, .701, 'The solid line shows the largest possible', 11.6)
    text(.563, .675, 'change of 0.020 µm. One count suffices.', 11.6)
    text(.563, .626, 'With only that change limit', 13.8, RED, True)
    text(.563, .594, 'The red line changes by at most 0.015 µm', 11.6)
    text(.563, .568, 'but reaches +0.0275 µm at check 3. It misses three', 11.6)
    text(.563, .542, 'readings and allows a match. Four counts are needed.', 11.6)
    text(.046, .486, 'Vertical axis shows zero position in µm. Lines join the observations. Motion between checks is unknown.',
         11, MUTED)
    line(.046, .458, .954, .458)
    text(.046, .421, 'How much reading error still permits one count?', 15.5, INK, True)
    for x, code, label in ((.686, '1', 'One count'), (.816, '4', 'Four counts')):
        line(x, .421, x+.025, .421, COLORS[code], 4.6)
        text(x+.033, .421, label, 10.8)
    text(.046, .372, 'Five checks', 11.5, MUTED, True)
    text(.335, .372, 'Allowed error ε in each reading (µm)', 11.3, MUTED, True)
    text(.835, .372, 'One count for', 11.3, MUTED, True)

    def x(d):
        return .335+.445*float(d)/.08

    for j in range(9):
        pos = x(j/100)
        line(pos, .078, pos, .353)
        text(pos, .061, f'{j/100:.2f}' if j else '0', 10.2, MUTED, ha='center')
    text(.046, .216, 'Two checks with an open limit', 11.5, MUTED, True)
    for j, (name, mode, label) in enumerate(ROWS):
        y = .337-.030*j-(.037 if j >= 4 else 0)
        text(.046, y, label, 11.1)
        verdict = 'Never'
        for a, b, left, right, choice in limits[name, mode]:
            color = COLORS[choice]
            line(x(a), y, x(b), y, color, 4.7)
            if left:
                dot(x(a), y, color)
            if right:
                dot(x(b), y, color)
            if choice == '1':
                verdict = ('ε ≤ ' if right else 'ε < ')+f'{float(b):.3f}'
        text(.835, y, verdict, 11.1, RED if verdict == 'Never' else TEAL, True)
    text(.046, .022, 'Dots give the decision at equality. Each row ends at twice the zero radius. All examples are modeled.',
         10.9, MUTED)
    fig.savefig(destination, dpi=128, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
