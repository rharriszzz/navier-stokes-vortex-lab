"""R433. Mark each exact change in the two Narrow records and one staged example."""
import argparse
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from .plot_ring_lag_report import BLUE, LINE
from .plot_ring_map import INK, MUTED, RED, TEAL
from .plot_ring_remainder import read
from .ring_lag_mismatch_audit import sweep
from .ring_lag_mismatch_cases import scenarios
from .ring_lag_report_regions import minimum


def evidence(folder):
    """Check the plotted endpoints against saved order IDs and the entire sweep."""
    settings = {n: (s, t) for n, s, t in scenarios()}
    rows = read(folder, 'ranges')
    orders = read(folder, 'orders')
    site, = [r for r in read(folder, 'scopes')
             if (r['problem'], r['case'], r['measurement'], r['horizontal'])
             == ('pairs', 'all', 'combined', 'hidden')]
    if site['order_ids'] != '13285 16435 19375' or site['geometries'] != '1425':
        raise ValueError('unexpected signed orders')

    def intervals(name):
        data = [r for r in rows if r['scenario'] == name]
        pieces = []
        for r, run in zip(data, sweep(*settings[name]), strict=True):
            s = run.span
            cost = minimum(run.union, (1425,)) if run.union is not None else ''
            if (s != (F(r['lo']), F(r['hi']), r['left'] == '1', r['right'] == '1')
                    or cost != r['signed']):
                raise ValueError('changed interval', name)
            pieces.append((s, cost))
        return pieces

    changes = []
    for key in ('paired', 'margin', 'contact'):
        a, b = intervals('A-'+key), intervals('B-'+key)
        if ([s for s, cost in a] != [s for s, cost in b] or [v for s, v in a] != ['2', 'fail']
                or [v for s, v in b] != ['1', '4']):
            raise ValueError('wrong costs')
        left, right = (s for s, cost in a)
        if left.hi != right.lo or left.right == right.left:
            raise ValueError('wrong endpoint')
        changes.append((right.lo, right.left))
    if changes != [(0, False), (F('.02'), False), (F('.04'), True)]:
        raise ValueError('unexpected changes')

    r, = [r for r in read(folder, 'onsets') if r['scenario'] == 'A-stages' and r['scope'] == site['scope']]
    n, = [x for x in orders if x['scenario'] == r['scenario'] and x['geometry'] == '1425']
    if (n['signed_orders'] != site['order_ids'] or n['all'] != r['all']
            or [v for s, v in intervals('A-stages')] != ['', '', '2', '2', 'fail']):
        raise ValueError('unexpected staged example')
    starts = [(F(r[k].lstrip('>=')), r[k].startswith('>=')) for k in ('history', 'target', 'all')]
    if starts != [(F('.01'), True), (F('.0295'), False), (F('.08'), False)]:
        raise ValueError('unexpected contact')
    return changes, starts


def plot(folder, destination):
    changes, starts = evidence(folder)
    fig = plt.figure(figsize=(13.5, 9.6))

    def text(x, y, words, size=12, color=INK, bold=False, ha='left'):
        fig.text(x, y, words, va='center', ha=ha, fontsize=size, color=color,
                 weight='bold' if bold else 'normal')

    def line(x, y, u, v, color=LINE, lw=1, **kw):
        fig.add_artist(Line2D([x, u], [y, v], transform=fig.transFigure, color=color,
                              lw=lw, solid_capstyle='butt', **kw))

    def dot(x, y, color, included):
        fig.add_artist(Line2D([x], [y], transform=fig.transFigure, marker='o', markersize=8,
                              markerfacecolor=color if included else 'white',
                              markeredgewidth=1.8, markeredgecolor=color, zorder=5))

    def scale(y, stop, ticks):
        def number(x):
            return .249 + .452*float(x)/stop

        for t in ticks:
            line(number(t), y, number(t), y-.197, lw=.95, zorder=0)
            text(number(t), y+.018, f'{t:g}', 10.7, MUTED, ha='center')
        return number

    def ray(x, y, color):
        line(x, y, .709, y, color, lw=4.4)
        fig.add_artist(Line2D([.709], [y], transform=fig.transFigure, marker='>',
                              markersize=9, color=color))

    text(.045, .957, 'NARROW    /    POSITIONS AND BOTH SIGNED CHANGES IN CIRCULATION', 10.5, TEAL, True)
    text(.045, .905, 'How much mismatch can the saved counts tolerate?', 22, bold=True)
    text(.045, .857, 'κ is the largest allowed difference between the two step magnitudes in any pair. '
         'All distances are in µm.', 12, MUTED)
    line(.045, .819, .955, .819)
    text(.045, .773, 'Three calibrations for the same two target records', 15.8, bold=True)
    text(.045, .722, 'A needs 2 counts and B needs 1.', 12.2, TEAL, True)
    text(.428, .722, 'A can match even with 4 counts. B needs 4.', 12.2, RED, True)
    top = scale(.661, .05, (0, .01, .02, .03, .04, .05))
    text(.045, .679, 'Calibration', 11.1, MUTED, True)
    text(.753, .679, 'Fewer counts suffice', 11.1, MUTED, True)
    captions = [('Original readings', 'Only at κ = 0'), ('Narrower reading', 'Through κ = 0.02'),
                ('Isolated contact', 'Below κ = 0.04')]
    for i, ((t, included), (label, note)) in enumerate(zip(changes, captions, strict=True)):
        y = .63-.066*i
        text(.045, y, label, 12)
        text(.753, y, note, 12, TEAL, True)
        x = top(t)
        line(top(0), y+.009, x, y+.009, TEAL, 4.4)
        dot(top(0), y+.009, TEAL, True)
        dot(x, y+.009, TEAL, not included)
        ray(x, y-.009, RED)
        dot(x, y-.009, RED, included)

    line(.045, .431, .955, .431)
    text(.045, .388, 'A different calibration for A gives three distinct thresholds', 15.8, bold=True)
    text(.045, .346, 'The steps can fit before the target does. A match with four saved counts requires still more slack.',
         12, MUTED)
    bottom = scale(.283, .1, (0, .02, .04, .06, .08, .10))
    text(.045, .301, 'What becomes possible', 11.1, MUTED, True)
    text(.753, .301, 'Condition on κ', 11.1, MUTED, True)
    events = [('Calibration history', '≥ 0.01', BLUE), ('Observed target', '> 0.0295', TEAL),
              ('Match with 4 counts', '> 0.08', RED)]
    for i, ((t, included), (label, note, color)) in enumerate(zip(starts, events, strict=True)):
        y = .25-.065*i
        text(.045, y, label, 12)
        text(.753, y, note, 12.6, color, True)
        ray(bottom(t), y, color)
        dot(bottom(t), y, color, included)

    line(.045, .065, .955, .065)
    dot(.051, .032, INK, True)
    text(.065, .032, 'Included', 11.4, INK, True)
    dot(.173, .032, INK, False)
    text(.187, .032, 'Excluded', 11.4, INK, True)
    text(.955, .032, 'The arrows continue through κ = 0.4. These are modeled records.', 11.2, MUTED, ha='right')
    fig.savefig(destination, dpi=128, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
