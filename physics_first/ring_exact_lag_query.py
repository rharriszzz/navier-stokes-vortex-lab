"""Compare exact λ, a common λ of the reported sign, and the sign alone. Exact µm."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as F
from functools import cache, lru_cache
from itertools import pairwise

from .ring_anchors import PROBLEMS
from .ring_arrows_query import DOCS
from .ring_coupling import HORIZONTAL
from .ring_exact_lag import COUNTS, eligible, validate
from .ring_exact_lag_regions import MODES, bands, check_report, limits, match, plan, separation
from .ring_gaps_query import inventory
from .ring_intervals_query import CHOICES, details, geometry
from .ring_lag_sign_query import display
from .ring_signs import sign
from .ring_signs_query import length
from .ring_vertical_query import distinct


@cache
def groups():
    """Use the full seven-geometry result as key, including when x is known."""
    result = {}
    with (DOCS/'r425/groups.csv').open(newline='') as stream:
        for r in csv.DictReader(stream):
            site = None if r['case'] == 'all' else (r['case'], F(r['width_mm']))
            key = (r['problem'], r['measurement'], r['horizontal'], site,
                   tuple(map(int, r['geometries'].split())))
            result[key] = tuple(int(r[k]) for k in ('orders', 'comparisons', 'disjoint'))
    return result


@lru_cache(maxsize=2048)
def constructions(point, choice):
    """Compute each mask once for all maps, and keep its actual examples."""
    hits = {mode: {} for mode in MODES}
    for n, pair in geometry().items():
        for mode, item in match(n, pair, *point, choice).items():
            if item:
                hits[mode][n] = item
    return hits


def count(pool, group, items):
    by_pair = {geometry()[g]: t for g, t in items.items()}
    found = [(r, by_pair[r[3:]]) for r in pool if r[3:] in by_pair]
    n = distinct(r for r, _ in found)
    if group is None:
        disjoint = n  # A selected order can represent only one comparison.
    else:
        orders, comparisons, disjoint = groups()[*group, tuple(items)]
        if (len(found), n) != (orders, comparisons):
            raise ArithmeticError('group counts disagree')
    return found, (len(found), n, disjoint)


def regions(numbers, d, a, b, choice):
    """An open band or a strict threshold for each eligible geometry and direction."""
    if not numbers:
        return ['No match at any lag.']
    lines = [f'[{a}, {b}]    λ in [−{d/2}, {d/2})',
             'Exact matches occur inside the listed bands. A square bracket includes the endpoint.',
             'For each sign the two thresholds give union / sign. A match requires ν strictly above it.',
             f'ν cannot exceed {d/2}. With ν = 0 only zero λ is possible. Zero λ always separates.']
    for n, weight in sorted(Counter(numbers).items()):
        spans = bands(geometry()[n], d, a, b, choice)
        values = ' '.join(map(str, spans)) or 'none'
        lines.append(f'geometry {n}    comparisons {weight}    λ {values}')
        for direction in ('negative', 'positive'):
            old, common = limits(n, geometry()[n], d, a, b, choice, direction)
            lines.append(f'  {direction:<9}   {common} / {old}')
    return lines


def bounds(numbers, d, a, b, lag):
    """Closed right endpoints include the threshold. Test the lowest bound separately."""
    start = abs(lag)
    cuts = {start, d/2}
    for n in set(numbers):
        for key in COUNTS:
            cuts.update(v for v in limits(n, geometry()[n], d, a, b, key, sign(lag)) if v > start)
    yield f'{{{start}}}', start
    for lo, hi in pairwise(sorted(cuts)):
        yield f'({lo}, {hi}]', hi


GUIDE = ('Cells give comparisons / maximum disjoint. Orders equal comparisons here.',
         'Save lower facing first, then add upper far. Fail means four still leave a match.')
HEADER = 'record       none     lower       two       all    least counts'


def summary(pool, group, mode, choices):
    cells = []
    least = 'fail'
    for key, fields in COUNTS.items():
        _, (orders, matches, disjoint) = count(pool, group, choices[key])
        if orders != matches:
            raise ArithmeticError('two orders for one comparison')
        cells.append(f'{matches}/{disjoint}')
        if not matches and least == 'fail':
            least = len(fields)
    return f'{mode:<7}' + ''.join(f'{s:>10}' for s in cells) + f'    {least}'


def compare(pool, group, d, a, b, lag, slices):
    lines = ['Exact uses the measured λ. Union allows any shared λ with that sign and bound.',
             'Sign allows different λ with that sign and bound. Count each comparison once.',
             *GUIDE]
    for label, bound in slices:
        lines += [f'ν {label}', HEADER]
        for mode in MODES:
            options = {k: constructions((d, a, b, lag, bound), k)[mode] for k in COUNTS}
            lines.append(summary(pool, group, mode, options))
    return lines


def prospect(pool, group, d, a, b, bound):
    lines = [f'[{a}, {b}]    ν {bound}    choose the counts before reading λ',
             'Value saves the exact λ. Sign saves only its sign. Include every possible answer once.',
             *GUIDE, HEADER]
    for mode, choices in plan(geometry(), d, a, b, bound).items():
        options = {k: dict.fromkeys(mask) for k, mask in choices.items()}
        lines.append(summary(pool, group, mode, options))
    return lines


def query(d, a=None, b=None, lag=None, bound=None, choice='two', mode='exact',
          horizontal='hidden', problem='pairs', measurement='position', site=None,
          order=None, limit=1):
    """Show lag bands given [a,b], safe center intervals given λ, or counts given both."""
    if (a is None) != (b is None) or a is None and lag is None:
        raise ValueError('give [a,b], an exact lag or both')
    if mode not in (*MODES, 'compare', 'bounds', 'plan'):
        raise ValueError('unknown comparison')
    if mode == 'plan':
        if lag is not None or a is None or bound is None:
            raise ValueError('for planning give [a,b] and ν and leave λ unspecified')
        check_report(d, a, b, 0, bound, choice, horizontal)
    elif (lag is None or a is None) and (bound is not None or mode != 'exact'):
        raise ValueError('give both [a,b] and λ to compare with the sign')
    if mode == 'bounds' and bound is not None:
        raise ValueError('bounds already shows every compatible ν')
    if type(limit) is not int or limit < 0:
        raise ValueError('expected a nonnegative example limit')
    validate(d, a if a is not None else 0, b if b is not None else 0,
             lag if lag is not None else 0, choice, horizontal)
    d = F(d)
    if lag is not None:
        lag = F(lag)
        if a is not None:
            if bound is None:
                bound = abs(lag)
            check_report(d, a, b, lag, bound, choice, horizontal)
            bound = F(bound)
    if site is not None:
        if (not isinstance(site, (list, tuple)) or len(site) != 2 or not isinstance(site[0], str)
                or not site[0] or type(site[1]) not in (str, int, F)):
            raise ValueError('expected a map name and an exact width')
        site = (site[0], F(site[1]))
    ids, pool = inventory(problem, measurement, site)
    group = (problem, measurement, horizontal, site)
    if order is not None:
        if type(order) is not int or str(order) not in ids:
            if (type(order) is int and measurement == 'combined'
                    and str(order) in inventory(problem, 'position', site)[0]):
                return [f'No signed circulation link for order {order}.']
            raise ValueError('order outside selection')
        group = None
        pool = [r for r in pool if r[2] == str(order)]
    pool = [r for r in pool if eligible(r[3:], d, horizontal)]
    index = {pair: n for n, pair in geometry().items()}
    numbers = tuple(index[row[3:]] for row in pool)
    scope = f'{site[0].title()} {site[1]} mm · ' if site else ''
    if order is not None:
        scope += f'order {order} · '
    total = len(ids) if order is None else 1
    lines = [f'{problem} · {measurement} · spacing {d} µm · x {horizontal} · {scope}eligible orders {total}',
             'Both starts and four movements · centers at −s · λ far minus facing · lengths in µm']
    if not ids:
        return lines + ['No signed circulation link on this map.']
    if mode == 'plan':
        return lines + prospect(pool, group, d, F(a), F(b), F(bound))
    if mode not in ('compare', 'bounds'):
        lines.append(f'Saved gaps · {CHOICES[choice]}')
    if lag is None:
        return lines + regions(numbers, d, a, b, choice)
    if a is None:
        spans = separation((geometry()[n] for n in set(numbers)), d, lag, choice, horizontal)
        lines.append(f'λ {lag}    no matches exactly when [a,b] fits in one of these closed ranges')
        lines.append('    '.join(f'[{lo}, {hi}]' for lo, hi in spans))
        if len(spans) > 1:
            lines.append('Keep the ranges separate, even where they meet or overlap.')
        return lines
    a, b = F(a), F(b)
    lines.append(f'[{a}, {b}]    λ {lag}    sign {sign(lag)}')
    if mode in ('compare', 'bounds'):
        slices = bounds(numbers, d, a, b, lag) if mode == 'bounds' else [(str(bound), bound)]
        return lines + compare(pool, group, d, a, b, lag, slices)
    items = constructions((d, a, b, lag, bound), choice)[mode]
    found, counts = count(pool, group, items)
    lines.append(f'{mode}    ν {bound}    {display(counts)}')
    if mode != 'exact' and found and limit:
        lines.append('Only the sign and bound constrain the example.' if mode == 'sign' else
                     'The example can use any common λ of that sign within the bound.')
    for row, item in found[:limit]:
        lines.extend(details(row, d, item, choice, measurement))
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__,
        epilog='Use --lag=-1/5 for negative fractions. Omit λ for bands or [a,b] for safe intervals.')
    parser.add_argument('--increment', required=True, type=length, help='known spacing δ in µm')
    parser.add_argument('--a', type=length, help='closed lower endpoint of s')
    parser.add_argument('--b', type=length, help='closed upper endpoint of s')
    parser.add_argument('--exact', type=length, help='set both endpoints to this shift s')
    parser.add_argument('--lag', type=length, help='exact signed λ, using −δ/2 at a half step')
    parser.add_argument('--lag-bound', type=length, help='comparison bound ν, default |λ|')
    parser.add_argument('--counts', choices=COUNTS, help='default two, lower facing and upper far')
    options = parser.add_mutually_exclusive_group()
    options.add_argument('--mode', choices=MODES, default='exact', help='which examples to show')
    options.add_argument('--compare', dest='mode', action='store_const', const='compare',
                         help='all counts, comparisons and minima')
    options.add_argument('--bounds', dest='mode', action='store_const', const='bounds',
                         help='compare at every compatible bound')
    options.add_argument('--plan', dest='mode', action='store_const', const='plan',
                         help='choose counts to work at every λ before reading it. Give [a,b] and ν')
    parser.add_argument('--horizontal', choices=HORIZONTAL, default='hidden')
    parser.add_argument('--problem', choices=PROBLEMS, default='pairs')
    parser.add_argument('--measurement', choices=('position', 'combined'), default='position')
    parser.add_argument('--map', nargs=2, metavar=('NAME', 'WIDTH_MM'))
    parser.add_argument('--order', type=int)
    parser.add_argument('--limit', type=int, default=1, help='maximum examples for a single choice')
    args = parser.parse_args()
    if args.counts and args.mode in ('compare', 'bounds', 'plan'):
        parser.error('comparison already shows all four choices')
    if args.exact is not None:
        if args.a is not None or args.b is not None:
            parser.error('give either --exact or the interval endpoints')
        args.a = args.b = args.exact
    try:
        lines = query(args.increment, args.a, args.b, args.lag, args.lag_bound, args.counts or 'two',
                      args.mode, args.horizontal, args.problem, args.measurement,
                      args.map, args.order, args.limit)
    except (ValueError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    print(*lines, sep='\n')


if __name__ == '__main__':
    main()
