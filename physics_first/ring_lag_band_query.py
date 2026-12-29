"""Choose counts for a direction unresolved near zero and one circular reading."""
import argparse
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import pairwise

from .ring_anchors import PROBLEMS
from .ring_coupling import HORIZONTAL
from .ring_exact_lag import eligible
from .ring_gaps_query import inventory
from .ring_intervals_query import CHOICES, details, geometry
from .ring_lag_band import COUNTS, D, H, MODES, category, possible, validate
from .ring_lag_band_regions import band_cuts, first, limits
from .ring_lag_plan_query import select, show, threshold
from .ring_lag_plan_regions import bound_cuts
from .ring_lag_sign_query import display
from .ring_signs_query import length

VIEWS = ('compare', 'radii', 'bands', 'bounds', 'onsets')
ROWS = ('value', 'reading', 'sign', 'joint', 'category', 'intersection', 'band', 'hidden')
GUIDE = (
    'Cells show matches / maximum disjoint. Fail means even four counts can match.',
    'Lower saves lower facing. Two adds upper far. All saves both gaps on each side.',
    'Value uses the exact offset. Reading allows error η. Hidden uses just the bound ν.',
    'Sign uses the exact direction. Joint requires that sign and the reading together.',
    'Category reports unresolved at |λ| ≤ τ. Band requires the category and reading together.',
    'Intersection allows different offsets for the two tests on the same order.',
)


@lru_cache(maxsize=4096)
def masks(a, b, nu, tau, eta):
    """Keep geometry IDs until selecting the problem, map, alignment or order."""
    result = {}
    for key in COUNTS:
        decisions = {n: limits(n, a, b, nu, tau, key).decisions(eta) for n in sorted(geometry())}
        for i, mode in enumerate(MODES):
            result[mode, key] = tuple(n for n, row in decisions.items() if row[i])
        result['intersection', key] = tuple(n for n in result['reading', key]
                                            if n in result['category', key])
    return result


def pieces(numbers, a, b, nu, tau, eta):
    """Keep zero separate, then merge only identical selected sets for every row."""
    pool = set(numbers)
    if nu is None:
        axis, cuts = 'ν', bound_cuts(a, b)
    elif tau is None:
        axis, cuts = 'τ', band_cuts(a, b, nu)
    else:
        axis = 'η'
        cuts = {F(0), H}
        for n in pool:
            for key in COUNTS:
                cuts.update(t.radius for t in limits(n, a, b, nu, tau, key) if t)
        cuts = sorted(cuts)

    def at(t):
        return tuple(t if x is None else x for x in (nu, tau, eta))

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
    for label, v, t, r in sections:
        answers = masks(a, b, v, t, r)
        if label:
            lines.append(label)
        lines.append(f'{"record":<13}'+''.join(f'{k:>10}' for k in COUNTS)+'    least counts')
        for mode in ROWS:
            cost = 'fail'
            cells = []
            for key, fields in COUNTS.items():
                # All eleven masks have the same matching and cover certificates as R427.
                _, (orders, count, disjoint) = select(pool, group, answers[mode, key])
                if orders != count:
                    raise ArithmeticError('two orders for one comparison')
                if not count and cost == 'fail':
                    cost = len(fields)
                cells.append(f'{count}/{disjoint}')
            lines.append(f'{mode:<13}'+''.join(f'{s:>10}' for s in cells)+f'    {cost}')
    return lines


def onsets(numbers, a, b, nu, tau):
    lines = ['Band match for η in µm. > excludes equality. ≥ includes equality.',
             'Selection or geometry     ' + ' '.join(f'{key:>12}' for key in COUNTS)]
    scopes = [('selection', numbers)]
    scopes.extend((f'{n} × {count}', (n,)) for n, count in sorted(Counter(numbers).items()))
    for label, pool in scopes:
        tests = [threshold(first(pool, a, b, nu, tau, key)) for key in COUNTS]
        lines.append(f'{label:<26}' + ' '.join(f'{t:>12}' for t in tests))
    return lines


def query(a, b, nu=None, tau=None, eta=None, choice='two', mode='band', horizontal='hidden',
          problem='pairs', measurement='position', site=None, order=None, limit=1):
    """Return lines for one record, a table, first radii or a complete parameter slice."""
    if mode not in ('band', 'category', *VIEWS):
        raise ValueError('unknown comparison')
    if (nu is None) != (mode == 'bounds'):
        raise ValueError('give --bound except for --bounds')
    if (tau is None) != (mode == 'bands'):
        raise ValueError('give --band except for --bands')
    if (eta is None) != (mode in ('category', 'radii', 'onsets')):
        raise ValueError('give --radius except for --mode category, --radii or --onsets')
    if type(limit) is not int or limit < 0:
        raise ValueError('expected a nonnegative example limit')
    validate(a, b, *(0 if x is None else x for x in (nu, tau, eta)), choice, horizontal=horizontal)
    a, b = F(a), F(b)
    if site is not None:
        if (not isinstance(site, (tuple, list)) or len(site) != 2 or not isinstance(site[0], str)
                or not site[0] or type(site[1]) not in (str, int, F)):
            raise ValueError('expected a map name and an exact width')
        site = (site[0].lower(), F(site[1]))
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
    nu, tau, eta = (None if x is None else F(x) for x in (nu, tau, eta))
    report = f's in [{show(a)}, {show(b)}]'
    for label, x in (('|λ| ≤', nu), ('band half-width τ', tau), ('radius η', eta)):
        if x is not None:
            report += f'    {label} {show(x)}'
    lines.append(report)
    if mode == 'onsets':
        return lines + onsets(numbers, a, b, nu, tau)
    if mode in VIEWS:
        sections = [('', nu, tau, eta)] if mode == 'compare' else pieces(numbers, a, b, nu, tau, eta)
        return lines + compare(pool, group, a, b, sections)

    radius = H if mode == 'category' else eta
    answer = masks(a, b, nu, tau, radius)
    found, counts = select(pool, group, answer[mode, choice])
    lines.extend((f'Saved gaps · {CHOICES[choice]}', f'{mode}    {display(counts)}'))
    reports = 'category and reading' if mode == 'band' else 'category'
    lines.append(f'Match for some {reports}.' if found else f'Separated for every {reports}.')
    if mode == 'band':
        t = first(numbers, a, b, nu, tau, choice)
        lines.append(f'A match requires η {threshold(t)}.' if t else 'No radius admits a match.')
    for row in found[:limit]:
        item = possible(row[3:], a, b, nu, tau, radius, choice, mode, horizontal)
        if not item:
            raise ArithmeticError('missing construction')
        x, y = item.marks.a.lag, item.marks.b.lag
        line = f'Common category {category(x, tau)} · true offsets {show(x)}, {show(y)} µm'
        if item.ell is not None:
            line += f' · reading ℓ {show(item.ell)} µm'
        lines.append(line)
        lines.extend(details(row, D, item.marks, choice, measurement))
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__, epilog='Use --exact=-3/10 for a negative fraction.')
    parser.add_argument('--a', type=length, help='closed lower endpoint of s')
    parser.add_argument('--b', type=length, help='closed upper endpoint of s')
    parser.add_argument('--exact', type=length, help='fix the center shift s')
    parser.add_argument('--bound', type=length, help='independent bound ν on |λ| in [0,0.4] µm')
    parser.add_argument('--band', type=length, help='unresolved for |λ| ≤ τ, give half-width τ in [0,0.4] µm')
    parser.add_argument('--radius', type=length, help='closed circular error η in [0,0.4] µm')
    parser.add_argument('--counts', choices=COUNTS, help='default two, lower facing and upper far')
    options = parser.add_mutually_exclusive_group()
    options.add_argument('--mode', choices=('band', 'category'), default='band',
                         help='band uses both observations, category omits the reading and --radius')
    for mode, description in zip(VIEWS, (
        'compare all choices and observations', 'vary η, omit --radius',
        'vary τ, omit --band', 'vary ν, omit --bound',
        'first matching radii by choice, omit --radius'), strict=True):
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
        lines = query(args.a, args.b, args.bound, args.band, args.radius, args.counts or 'two',
                      args.mode, args.horizontal, args.problem, args.measurement, args.map,
                      args.order, args.limit)
    except (ValueError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    print(*lines, sep='\n')


if __name__ == '__main__':
    main()
