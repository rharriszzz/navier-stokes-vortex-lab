"""Choose counts before learning the true offset sign and a reading with circular error."""
import argparse
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import pairwise

from . import ring_lag_plan_query as prior
from .ring_anchors import PROBLEMS
from .ring_coupling import HORIZONTAL
from .ring_exact_lag import eligible
from .ring_gaps_query import inventory
from .ring_intervals_query import CHOICES, details, geometry
from .ring_lag_joint import COUNTS, D, H, MODES, possible, validate
from .ring_lag_joint_regions import first, limits
from .ring_lag_plan_query import select, show, threshold
from .ring_lag_plan_regions import bound_cuts
from .ring_lag_sign_query import display
from .ring_signs import sign
from .ring_signs_query import length

VIEWS = ('compare', 'radii', 'bounds', 'onsets')
ROWS = ('value', 'reading', 'sign', 'intersection', 'joint', 'hidden')
GUIDE = (
    'Cells show matching comparisons / maximum disjoint. Fail means four counts can still match.',
    'Lower saves lower facing. Two adds upper far. All saves both gaps on each side.',
    'Value uses the exact offset. Reading allows error η. Sign uses the exact direction.',
    'Intersection allows a different pair of offsets for each test on the same order.',
    'Joint requires both tests on one pair. Hidden uses only the bound ν.',
)


@lru_cache(maxsize=4096)
def masks(a, b, nu, eta):
    """Intersect orders before filtering by map. Compare against the joint calculation."""
    result = {}
    for key in COUNTS:
        decisions = {n: limits(n, a, b, nu, key).decisions(eta) for n in sorted(geometry())}
        for i, mode in enumerate(MODES):
            result[mode, key] = tuple(n for n, row in decisions.items() if row[i])
        result['intersection', key] = tuple(n for n in result['sign', key]
                                            if n in result['reading', key])
    return result


def pieces(numbers, a, b, nu, eta):
    """Keep zero separately and merge only identical selected geometry sets."""
    pool = set(numbers)
    if nu is None:
        cuts = bound_cuts(a, b)
        axis = 'ν'
    else:
        cuts = {F(0), H}
        for n in pool:
            for key in COUNTS:
                cuts.update(t.radius for t in limits(n, a, b, nu, key) if t)
        cuts = sorted(cuts)
        axis = 'η'

    def at(t):
        return (t, eta) if nu is None else (nu, t)

    yield axis+' {0}', *at(F(0))
    spans = []
    for lo, hi in pairwise(cuts):
        signature = tuple(pool.intersection(ids) for ids in masks(a, b, *at(hi)).values())
        if spans and signature == spans[-1][2]:
            lo = spans.pop()[0]
        spans.append((lo, hi, signature))
    for lo, hi, _ in spans:
        yield f'{axis} ({show(lo)}, {show(hi)}]', *at(hi)


def compare(pool, group, a, b, sections):
    lines = list(GUIDE)
    for label, v, r in sections:
        answers = masks(a, b, v, r)
        if label:
            lines.append(label)
        lines.append(f'{"record":<13}'+''.join(f'{k:>10}' for k in COUNTS)+'    least counts')
        for mode in ROWS:
            cost = 'fail'
            cells = []
            for key, fields in COUNTS.items():
                # The 11 masks and all 968 certificates are identical to R427.
                _, (orders, count, disjoint) = select(pool, group, answers[mode, key])
                if orders != count:
                    raise ArithmeticError('two orders for one comparison')
                if not count and cost == 'fail':
                    cost = len(fields)
                cells.append(f'{count}/{disjoint}')
            lines.append(f'{mode:<13}'+''.join(f'{s:>10}' for s in cells)+f'    {cost}')
    return lines


def onsets(numbers, a, b, nu):
    lines = ['Joint match for η in µm. > excludes equality. ≥ includes equality.',
             'Selection or geometry     ' + ' '.join(f'{key:>12}' for key in COUNTS)]
    scopes = [('selection', numbers)]
    scopes.extend((f'{n} × {count}', (n,)) for n, count in sorted(Counter(numbers).items()))
    for label, pool in scopes:
        tests = [threshold(first(pool, a, b, nu, key)) for key in COUNTS]
        lines.append(f'{label:<26}' + ' '.join(f'{t:>12}' for t in tests))
    return lines


def query(a, b, nu=None, eta=None, choice='two', mode='joint', horizontal='hidden',
          problem='pairs', measurement='position', site=None, order=None, limit=1):
    """Inspect one count choice, compare all, or vary one calibration parameter."""
    if mode in prior.MODES:
        return prior.query(a, b, nu, eta, choice, mode, horizontal, problem,
                           measurement, site, order, limit)
    if mode not in ('joint', *VIEWS):
        raise ValueError('unknown comparison')
    if (nu is None) != (mode == 'bounds'):
        raise ValueError('give --bound except for --bounds')
    if (eta is not None) != (mode in ('compare', 'joint', 'bounds')):
        raise ValueError('give --radius for joint, --compare or --bounds only')
    if type(limit) is not int or limit < 0:
        raise ValueError('expected a nonnegative example limit')
    validate(a, b, 0 if nu is None else nu, 0 if eta is None else eta, choice, horizontal=horizontal)
    a, b = F(a), F(b)
    if site is not None:
        if (not isinstance(site, (tuple, list)) or len(site) != 2 or not isinstance(site[0], str)
                or not site[0] or type(site[1]) not in (str, int, F)):
            raise ValueError('expected a map name and an exact width')
        site = (site[0], F(site[1]))
    ids, candidates = inventory(problem, measurement, site)
    group = (problem, measurement, horizontal, site)
    if order is not None:
        if type(order) is not int or str(order) not in ids:
            if (type(order) is int and measurement == 'combined'
                    and str(order) in inventory(problem, 'position', site)[0]):
                return [f'No signed circulation link for order {order}.']
            raise ValueError('order outside selection')
        group = None
        candidates = [row for row in candidates if row[2] == str(order)]
    pool = [row for row in candidates if eligible(row[3:], D, horizontal)]
    index = {pair: n for n, pair in geometry().items()}
    numbers = tuple(index[row[3:]] for row in pool)
    scope = f'{site[0].title()} {show(site[1])} mm · ' if site else ''
    if order is not None:
        scope += f'order {order} · '
    total = len(ids) if order is None else 1
    lines = [f'{problem} · {measurement} · x {horizontal} · {scope}eligible orders {total}',
             'Both starts and four movements · 0.8 µm spacing · centers at −s · lengths in µm']
    if not ids:
        return lines + ['No signed circulation link on this map.']
    report = f's in [{show(a)}, {show(b)}]'
    if nu is not None:
        nu = F(nu)
        report += f'    |λ| ≤ {show(nu)}'
    if eta is not None:
        eta = F(eta)
        report += f'    radius η {show(eta)}'
    lines.append(report)
    if mode == 'onsets':
        return lines + onsets(numbers, a, b, nu)
    if mode in ('compare', 'radii', 'bounds'):
        sections = [('', nu, eta)] if mode == 'compare' else pieces(numbers, a, b, nu, eta)
        return lines + compare(pool, group, a, b, sections)

    answer = masks(a, b, nu, eta)
    found, counts = select(pool, group, answer['joint', choice])
    separate, _ = select(pool, group, answer['intersection', choice])
    lines.extend((f'Saved gaps · {CHOICES[choice]}', f'joint    {display(counts)}'))
    lines.append('Match for some sign and reading.' if found else 'Separated for every sign and reading.')
    t = first(numbers, a, b, nu, choice)
    lines.append(f'A joint match requires η {threshold(t)}.' if t else 'No radius admits a joint match.')
    if len(separate) > len(found):
        lines.append(f'Extra matches from intersecting the separate lists · {len(separate)-len(found)}')
    for row in found[:limit]:
        item = possible(row[3:], a, b, nu, eta, choice, horizontal=horizontal)
        if not item:
            raise ArithmeticError('missing construction')
        lines.append(f'Common true sign {sign(item.marks.a.lag)} · reading ℓ {show(item.ell)} µm')
        lines.extend(details(row, D, item.marks, choice, measurement))
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__, epilog='Use --exact=-3/10 for a negative fraction.')
    parser.add_argument('--a', type=length, help='closed lower endpoint of s')
    parser.add_argument('--b', type=length, help='closed upper endpoint of s')
    parser.add_argument('--exact', type=length, help='fix the center shift s')
    parser.add_argument('--bound', type=length, help='independent bound ν on |λ| in [0,0.4] µm')
    parser.add_argument('--radius', type=length, help='closed circular error η in [0,0.4] µm')
    parser.add_argument('--counts', choices=COUNTS, help='default two, lower facing and upper far')
    options = parser.add_mutually_exclusive_group()
    options.add_argument('--mode', choices=MODES, default='joint', help='default joint')
    for mode, description in zip(VIEWS, (
        'compare all choices and observations', 'vary η, omit --radius',
        'vary ν, omit --bound', 'first joint matches by choice, omit --radius'), strict=True):
        options.add_argument('--'+mode, dest='mode', action='store_const', const=mode, help=description)
    parser.add_argument('--horizontal', choices=HORIZONTAL, default='hidden')
    parser.add_argument('--problem', choices=PROBLEMS, default='pairs')
    parser.add_argument('--measurement', choices=('position', 'combined'), default='position')
    parser.add_argument('--map', nargs=2, metavar=('NAME', 'WIDTH_MM'))
    parser.add_argument('--order', type=int)
    parser.add_argument('--limit', type=int, default=1, help='maximum examples for a single choice')
    args = parser.parse_args()
    if args.counts and args.mode in VIEWS:
        parser.error('this view already shows all four choices')
    if args.exact is not None:
        if args.a is not None or args.b is not None:
            parser.error('give either --exact or the two interval endpoints')
        args.a = args.b = args.exact
    try:
        lines = query(args.a, args.b, args.bound, args.radius, args.counts or 'two', args.mode,
                      args.horizontal, args.problem, args.measurement, args.map, args.order, args.limit)
    except (ValueError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    print(*lines, sep='\n')


if __name__ == '__main__':
    main()
