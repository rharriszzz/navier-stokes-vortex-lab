"""R438. Two strict crossings on the same sets of physical positions."""
import argparse
from fractions import Fraction as F
from pathlib import Path
from typing import NamedTuple

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from .plot_ring_map import INK, MUTED, RED, TEAL
from .plot_ring_remainder import read
from .ring_lag_reference import compare
from .ring_lag_reference_cases import scenarios
from .ring_lag_reference_paths import exclusive

LINE = '#ccd9dd'
BLUE = '#2755a0'
AMBER = '#aa5107'
WASH = '#ccebe4'
A = F('.010')
EXAMPLES = {'B-shared@1/200': (A, A/2, 3*A/2), 'B-radius': (-A/2, F(0), A)}


class Panel(NamedTuple):
    name: str
    rho: F
    error: F
    correction: F
    first: F
    second: F
    largest: F
    counts: tuple[int, int]


def region(row):
    return F(row['lo']), F(row['hi']), row['left'] == '1', row['right'] == '1'


def evidence(folder):
    """Require the sweep, signed choices, paths and crossing corrections to agree."""
    cases = {n: (h, k, r, c, e, t) for n, _, h, k, r, c, e, t in scenarios() if n in EXAMPLES}
    sites = [r for r in read(folder, 'scopes') if r['case'] == 'all'
             and (r['problem'], r['measurement']) == ('pairs', 'combined')]
    if len(sites) != 2 or {r['order_ids'] for r in sites} != {'13285 16435 19375'}:
        raise ValueError('signed orders')
    fields = {name: [row for row in read(folder, name) if row['scenario'] in EXAMPLES]
              for name in ('cases', 'ranges', 'summary', 'by_map', 'changes', 'corrections',
                           'profiles', 'exclusive')}
    if fields['exclusive']:
        raise ValueError('different physical histories')
    for i, (name, (u, z1, z2)) in enumerate(EXAMPLES.items()):
        h, k, r, c, e, t = cases[name]
        case, = (q for q in fields['cases'] if q['scenario'] == name)
        if not (k == 0 and c == (0, 0) and r == F(case['rho']) and e == F(case['epsilon'])
                and cases['B-radius'][0] == h and max(r, e) <= 2*A):
            raise ValueError('changed inputs')
        beta = abs(u)
        least = []
        for mode, check in compare(*cases[name]).items():
            def select(table):
                return [row for row in fields[table] if (row['scenario'], row['mode']) == (name, mode)]
            q = check.model
            if exclusive(q):
                raise ValueError('unexpected path difference')
            fixed = mode == 'fixed'
            level = A if fixed else A+u
            crosses = z1 < level < z2
            witness = q.realize(F('.20') if crosses else F('.15'), F('.10'), beta,
                                zeros=(z1, z2), correction=u)
            if not (witness.steps[1].z-witness.steps[0].z == A
                    and tuple(s.w for s in witness.indicated) ==
                    tuple(z if fixed else z-u for z in (z1, z2))):
                raise ValueError('lost the indicated crossing')
            probe, = (row for row in select('summary') if F(row['beta']) == beta)
            costs = {row['least'] for row in select('by_map') if row['interval'] == probe['interval']
                     and row['scope'] in {s['scope'] for s in sites}}
            if costs != {'4' if crosses else '1'}:
                raise ValueError('least choice with both signed changes')
            least.append(int(costs.pop()))
            onsets = [(*region(row), int(row['signed'])) for row in select('ranges')]
            cut = A/2 if not i else F(0)
            expected = ([(0, cut, True, True, 1), (cut, 2*r, False, True, 4)] if crosses
                        else [(0, 2*r, True, True, 1)])
            if onsets != expected:
                raise ValueError('decision contact')
            peak, = select('profiles')
            d = F(peak['base'])
            if not (region(peak) == (0, 2*r, True, True) and peak['rate'] == '0'
                    and peak['attained'] == '1' and d == 2*min(e, r)):
                raise ValueError('physical motion')
            spans = [region(row) for row in select('changes') if row['sample'] == probe['sample']]
            if spans != [(-d, d, True, True)]:
                raise ValueError('signed movement')
            hit = [region(row) for row in select('corrections')
                   if row['sample'] == probe['sample'] and row['tile'] == '4']
            wanted = (A/2, A, False, True) if fixed else (-A/2, 0, True, False)
            if hit != ([wanted] if crosses else []):
                raise ValueError('corrections admitting both signs')
        if tuple(least) != ((4, 1) if not i else (1, 4)):
            raise ValueError('unexpected example')
        yield Panel(name, r, e, u, z1, z2, d, tuple(least))


def label(x, signed=False):
    return f'{float(x):+.3f}'.replace('-', '−').lstrip('+' if not signed else ' ') if x else '0'


def diagram(ax, case):
    """Exact piecewise-linear envelope of allowed z against the common u."""
    r, e, beta = case.rho, case.error, abs(case.correction)
    points = sorted({-beta, beta, *(x for x in (e-r, r-e) if abs(x) < beta)})
    lower = [float(max(-r, u-e)) for u in points]
    upper = [float(min(r, u+e)) for u in points]
    ax.fill_between(list(map(float, points)), lower, upper, facecolor=WASH,
                    edgecolor=TEAL, lw=1.2, zorder=2)
    ax.set_xlim(-.012, .012)
    ax.set_ylim(-.022, .022)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_axisbelow(True)
    xticks = [-A, -A/2, 0, A/2, A]
    yticks = [-2*A, -A, 0, A, 2*A]
    ax.set_xticks(list(map(float, xticks)), [label(v) for v in xticks])
    ax.set_yticks(list(map(float, yticks)), [label(v) for v in yticks])
    ax.grid(color=LINE, lw=.75)
    ax.tick_params(axis='both', length=0, colors=MUTED, labelsize=10.9, pad=6)
    ax.set_xlabel('Correction u (µm)', color=INK, fontsize=11.8, labelpad=7)
    ax.set_ylabel('Physical zero z (µm)', color=INK, fontsize=11.8, labelpad=7)
    for same, color in enumerate((BLUE, AMBER)):
        ax.plot([-.011, .011], [.010-.011*same, .010+.011*same],
                color=color, lw=2.4, linestyle='--' if same else '-', zorder=3)
    u = float(case.correction)
    ax.plot([u, u], [float(case.first), float(case.second)], color=INK, lw=2.1, zorder=4)
    for j, y in enumerate((case.first, case.second), 1):
        ax.plot(u, float(y), 'o', ms=15, mec='white', mew=1.2, mfc=INK, zorder=5)
        ax.text(u, float(y), str(j), color='white', weight='bold', fontsize=9.5,
                ha='center', va='center', zorder=6)


def plot(folder, destination):
    panels = tuple(evidence(folder))
    fig = plt.figure(figsize=(14.4, 10.6), facecolor='white')

    def text(x, y, words, size=12, color=INK, bold=False, align='left'):
        fig.text(x, y, words, fontsize=size, color=color, weight='bold' if bold else 'normal',
                 ha=align, va='center', fontfamily='DejaVu Sans')

    def rule(y):
        fig.add_artist(Line2D((.045, .955), (y, y), transform=fig.transFigure, color=LINE, lw=1))

    text(.045, .956, 'The same physical paths can require one count or four', 24, INK, True)
    text(.046, .911, 'Modeled Narrow B    /    Positions and both signed circulation changes    /    Two zero readings of 0',
         12.8, MUTED)
    rule(.883)
    text(.046, .845, 'For each allowed correction u, both checks can use any height in the shaded vertical slice.', 14, INK, True)
    text(.046, .811, 'Four counts are needed if check 1 can lie strictly below a threshold and check 2 strictly above it at that same u.',
         12.3, MUTED)
    legend = [Patch(facecolor=WASH, edgecolor=TEAL, label='Allowed physical zero z'),
              Line2D([], [], color=BLUE, lw=2.5, label='Fixed endpoints     z = 0.010'),
              Line2D([], [], color=AMBER, lw=2.5, ls='--', label='Same scale     z = 0.010 + u')]
    fig.legend(handles=legend, loc='center', bbox_to_anchor=(.5, .762), ncol=3, columnspacing=3.8,
               labelcolor=INK, frameon=False, fontsize=12.2, handlelength=2.8)
    for i, case in enumerate(panels):
        x = .048+i*.48
        u = case.correction
        heading = 'The readings limit the zero' if not i else 'The physical radius limits the zero'
        text(x, .701, heading, 15.4, INK, True)
        text(x, .662, f'ρ = {label(case.rho)}     ε₀ = {label(case.error)}     β = {label(abs(u))} µm',
             12.4, MUTED)
        ax = fig.add_axes([x+.052, .362, .364, .267])
        diagram(ax, case)
        text(x, .251, f'With u = {label(u, True)}, the example rises from {label(case.first)} to {label(case.second)} µm.',
             11.8, INK)
        text(x, .217, 'It crosses only the '+('fixed threshold.' if not i else 'same-scale threshold.'),
             12.4, BLUE if not i else AMBER, True)
        for j, choice in enumerate(case.counts):
            xx = x+j*.21
            text(xx, .151, ('Fixed endpoints', 'Same scale')[j], 12.1, MUTED)
            text(xx, .109, '4 counts' if choice == 4 else '1 count', 18.6, RED if choice == 4 else TEAL, True)
    rule(.071)
    text(.046, .036, 'Within each panel the physical paths agree for both references. The largest rise is 0.010 µm on the left and 0.020 µm on the right.',
         11.6, MUTED)
    fig.savefig(destination, dpi=132, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
