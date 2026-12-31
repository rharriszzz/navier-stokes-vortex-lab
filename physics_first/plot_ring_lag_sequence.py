"""R435. Show the same five checks in two orders and six exact decision ranges."""
import argparse
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from .plot_ring_map import INK, MUTED, RED, TEAL
from .plot_ring_remainder import read
from .ring_lag_plan_query import show
from .ring_lag_sequence import calibrate
from .ring_lag_sequence_cases import scenarios

LINE = '#d6e0e4'
PATH = '#42749a'
COLORS = {'1': TEAL, '4': RED, '': '#8998a2'}
EXAMPLES = {
    'B-shared': 'Two opposite limits',
    'B-interval-ends': 'Ends within ±0.01 µm',
    'B-middle': 'Test at check 3',
    'B-near': 'Test at check 2 or 4',
    'B-isolated': 'Isolated contact',
    'B-singleton': 'One exact value',
}


def span(r):
    return F(r['lo']), F(r['hi']), r['left'] == '1', r['right'] == '1'


def evidence(folder):
    """Read actual timelines and check one common path through the maxima."""
    cases = {n: (h, k, r, t) for n, h, k, r, t in scenarios()}
    site, = (r for r in read(folder, 'scopes') if r['case'] == 'all'
             and (r['problem'], r['measurement'], r['horizontal']) == ('pairs', 'combined', 'hidden'))
    results = {(r['scenario'], r['interval']): r for r in read(folder, 'by_map')
               if r['mode'] == 'ordered' and r['scope'] == site['scope']}
    limits = {name: [] for name in EXAMPLES}
    for r in read(folder, 'ranges'):
        name = r['scenario']
        if name not in EXAMPLES or r['mode'] != 'ordered':
            continue
        value = r['signed']
        item = results.get((name, r['interval']))
        if (value and (not item or item['least'] != value)
                or not value and (item or r['state'] != 'impossible history')):
            raise ValueError('least choice or history status')
        limits[name].append((*span(r), value))
    for name, rows in limits.items():
        if rows[0][0] or rows[-1][1] != 2*cases[name][2] or not rows[0][2] or not rows[-1][3]:
            raise ValueError('incomplete limits')
        for a, b in zip(rows, rows[1:]):
            if a[1] != b[0] or a[3] == b[2]:
                raise ValueError('change contact')
        if [q[-1] for q in rows if q[-1]] != ['1', '4']:
            raise ValueError('signed choices')
    if limits['B-near'] != [
            (*span(r), r['signed']) for r in read(folder, 'ranges')
            if r['scenario'] == 'B-far' and r['mode'] == 'ordered']:
        raise ValueError('reversal')

    pair = cases['B-near'][0][1]
    summaries, positions = read(folder, 'summary'), read(folder, 'positions')
    d = F('.015')
    curves = []
    for name, edges in (('B-near', (F('.15'), F('.10'))), ('B-middle', (F('.20'), F('.10')))):
        history, k, r, t = cases[name]
        index = history.index(pair)
        sample, = (s for s in summaries if s['scenario'] == name and s['mode'] == 'ordered'
                   and F(s['change']) == d)
        zones = [s for s in positions if s['scenario'] == name and s['sample'] == sample['sample']]
        path = tuple(max(F(s['hi']) for s in zones if int(s['pair']) == i) for i in range(1, 6))
        choice = results[name, sample['interval']]['least']
        if (path != (0, d, 2*d, d, 0) or (path[index] > F('.02')) != (choice == '4')
                or r != F('.03') or k != F('.06') or t != cases['B-shared'][3]):
            raise ValueError('five checks')
        calibrate(history, k, r).realize(*edges, d, zeros=path)
        curves.append((index, path, choice))
    return curves, limits


def plot(folder, destination):
    curves, limits = evidence(folder)
    fig = plt.figure(figsize=(12.8, 10.35), facecolor='white')

    def text(x, y, words, size=12, color=INK, bold=False, ha='left'):
        fig.text(x, y, words, ha=ha, va='center', fontsize=size, color=color,
                 weight='bold' if bold else 'normal', fontfamily='DejaVu Sans')

    def line(x, y, u, v, color=LINE, width=1, **kw):
        fig.add_artist(Line2D((x, u), (y, v), transform=fig.transFigure, color=color,
                              lw=width, solid_capstyle='butt', **kw))

    def dot(x, y, color, size=8):
        line(x, y, x, y, color, 0, marker='o', ms=size, mfc=color, mec='white', mew=1.45, zorder=6)

    text(.046, .962, 'Why the order of the checks matters', 22.3, INK, True)
    text(.046, .916, 'Narrow B   /   Positions and both signed circulation changes   /   Hidden horizontal alignment',
         12.3, MUTED)
    line(.046, .885, .954, .885)
    text(.046, .845, 'Same five checks, same limit of 0.015 µm per transition', 15.5, INK, True)
    text(.046, .807, 'The first and last checks fix the zero. A match with one or two counts needs z above 0.020 µm at the test.',
         11.9, MUTED)

    for side, (index, path, value) in enumerate(curves):
        left = .046+.475*side
        color = COLORS[value]
        label = 'One count suffices' if value == '1' else 'Four counts needed'
        text(left, .750, f'Test at check {index+1}', 13.5, INK, True)
        text(left+.421, .750, label, 13.2, color, True, 'right')

        def where(i):
            return left+.071+.084*i

        def height(z):
            return .557+float(z)*4.85

        for z in (0, .015, .02, .03):
            y = height(z)
            boundary = z == .02
            if z != .015:
                text(left+.056, y, f'{z:.3f}' if z else '0', 10.3, MUTED, boundary, 'right')
            line(where(0), y, where(4), y, MUTED if boundary else LINE, 1,
                 ls=(0, (4, 3)) if boundary else '-')
        for i, z in enumerate(path):
            x, y = where(i), height(z)
            if i:
                line(where(i-1), height(path[i-1]), x, y, PATH, 2.6)
            dot(x, y, color if i == index else PATH, 12.7 if i == index else 7.9)
            text(x, .530, str(i+1), 11, color if i == index else MUTED, i == index, 'center')
        text(left+.235, .487, 'Highest possible z at the test   '+f'{float(path[index]):.3f} µm',
             11.7, color, True, 'center')
    line(.5, .489, .5, .757)
    text(.5, .447, 'The blue line shows the highest attainable zero z (µm) at each check. The dashed line marks the strict threshold.',
         11.2, MUTED, ha='center')
    line(.046, .417, .954, .417)
    text(.046, .379, 'When one count suffices', 15.5, INK, True)
    for x, label, code in ((.437, 'One count', '1'), (.595, 'Four counts', '4'), (.765, 'Impossible history', '')):
        line(x, .379, x+.028, .379, COLORS[code], 4.6)
        text(x+.037, .379, label, 10.7, INK)

    def x(d):
        return .301+.435*float(d)/.08

    text(.046, .327, 'Calibration history', 11.1, MUTED, True)
    text(.301, .327, 'Change limit Δ per transition (µm)', 11.1, MUTED, True)
    text(.80, .327, 'One count for', 11.1, MUTED, True)
    for i in range(9):
        pos = x(i/100)
        line(pos, .079, pos, .310)
        text(pos, .060, f'{i/100:.2f}' if i else '0', 10.3, MUTED, ha='center')
    for i, (name, rows) in enumerate(limits.items()):
        y = .289-.039*i
        text(.046, y, EXAMPLES[name], 11.2)
        for a, b, l, r, value in rows:
            line(x(a), y, x(b), y, COLORS[value], 4.3)
            if l:
                dot(x(a), y, COLORS[value], 9.5)
            if r and a != b:
                dot(x(b), y, COLORS[value], 9.5)
            if value == '1':
                label = 'Δ = '+show(a) if a == b else ('Δ ≤ ' if r else 'Δ < ')+show(b)
                text(.80, y, label, 11.3, TEAL, True)
    text(.046, .021, 'A dot gives the decision at equality. Each line ends at twice that history’s zero radius. All examples are modeled.',
         10.9, MUTED)
    fig.savefig(destination, dpi=128, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
