"""Which reference counts suffice if the relative alignment direction is saved? Exact µm."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as F
from functools import cache, lru_cache

from .ring_anchors import PROBLEMS
from .ring_arrows_query import DOCS
from .ring_coupling import FINE, HORIZONTAL
from .ring_gaps_query import inventory
from .ring_intervals_query import CHOICES, details, geometry
from .ring_lag import horizontal_pairs
from .ring_lag_sign import COUNTS, SIGNS, possible, validate
from .ring_lag_sign_regions import RULES, TESTS, minimum, profile, selected, separation, slice_at
from .ring_origin_query import label
from .ring_signs import sign
from .ring_signs_query import length
from .ring_vertical_query import distinct


@cache
def groups():
    """The first two counts and the certified maximum with no record repeated."""
    result = {}
    with (DOCS/'r424/groups.csv').open(newline='') as stream:
        for r in csv.DictReader(stream):
            site = None if r['case'] == 'all' else (r['case'], F(r['width_mm']))
            key = (r['problem'], r['measurement'], r['horizontal'], site,
                   tuple(map(int, r['geometries'].split())))
            result[key] = tuple(int(r[k]) for k in ('orders', 'comparisons', 'disjoint'))
    return result


@lru_cache(maxsize=4096)
def constructions(point, choice, lag_sign):
    """The seven drawing combinations and signed assignments are unchanged from R423."""
    found = {n: item for n, pair in geometry().items()
             if (item := possible(pair, *point, choice, lag_sign=lag_sign))}
    if tuple(found) != selected(geometry(), profile(*point), choice, lag_sign):
        raise ArithmeticError('cycle rules and construction disagree')
    return found


def match(pool, point, choice, lag_sign, group):
    items = constructions(point, choice, lag_sign)
    by_pair = {geometry()[g]: t for g, t in items.items()}
    found = [(r, by_pair[r[3:]]) for r in pool if r[3:] in by_pair]
    n = distinct(r for r, _ in found)
    if group is None:
        disjoint = n  # A specified order can contribute only one comparison.
    else:
        orders, comparisons, disjoint = groups()[*group, tuple(items)]
        if (len(found), n) != (orders, comparisons):
            raise ArithmeticError('group counts disagree')
    return found, (len(found), n, disjoint)


def display(counts):
    orders, comparisons, disjoint = counts
    return f'orders {orders}    comparisons {comparisons}    disjoint {disjoint}'


def condition(rule, d):
    """Substitute the spacing and remove tautologies and impossible alternatives."""
    h = F(d)/2
    clauses = set()
    for clause in rule:
        terms = set()
        for test in clause:
            i, j, k, l, m = TESTS[test]
            base = i*d+j*(1-d)
            extent = (abs(k)+abs(l))*h
            if base+extent+m*h <= 0:
                break
            if base > extent or base == extent and m:
                continue
            if m:
                name = 'ν-a' if k else 'b+ν' if l else 'ν'
                terms.add(f'{name} > {-base}')
            else:
                terms.add(f'a < {base}' if k else f'b > {-base}')
        else:
            clauses.add(frozenset(terms))
    minimal = sorted(' and '.join(sorted(c)) for c in clauses if not any(p < c for p in clauses))
    return ' or '.join(minimal)


def conditions(numbers, d, choice, lag_sign):
    counts = Counter(condition(RULES[n, choice, lag_sign], d) for n in numbers)
    counts.pop('', None)
    if not counts:
        return ['No conflict for any interval and lag bound.']
    return [f'−{d/2} ≤ a ≤ b ≤ {d/2}    0 < ν ≤ {d/2}    zero ν gives no match',
            'Add each applicable line once. Check each “and” group before “or”.',
            *(f'  {n} if {rule}' for rule, n in counts.items())]


def compare(pool, point, group, numbers):
    _, a, b, lag = point
    lines = [f'[{a}, {b}]    width {b-a}    ν {lag}',
             'Each entry gives comparisons / maximum disjoint. Here orders equal comparisons.',
             'Lower keeps the lower facing count. Two adds the upper far count. All keeps all four.',
             'Reported counts each comparison once across all three possible answers.',
             'λ sign        none     lower       two       all    least counts']
    for sy in SIGNS:
        if not lag and sy in ('positive', 'negative'):
            lines.append(f'{sy:<10}  impossible with ν = 0')
            continue
        cells = []
        least = None
        for key, fields in COUNTS.items():
            _, (orders, n, disjoint) = match(pool, point, key, sy, group)
            if orders != n:
                raise ArithmeticError('two orders for one comparison')
            cells.append(f'{n}/{disjoint}')
            if n == 0 and least is None:
                least = len(fields)
        if least != minimum(numbers, profile(*point), sy):
            raise ArithmeticError('minimum disagrees with counts')
        result = 'fail' if least is None else least
        lines.append(f'{sy:<10}' + ''.join(f'{s:>10}' for s in cells) + f'    {result}')
    lines.append('Fail means even four counts leave a match.')
    return lines


def query(d, a=None, b=None, lag=None, choice='two', lag_sign='reported', horizontal='hidden',
          problem='pairs', measurement='position', site=None, order=None, limit=1):
    """Use all three lengths for counts, two for a slice, ν for ranges or none for rules."""
    unknown = (a, b, lag).count(None)
    if (unknown == 2 and lag is None) or (choice == 'compare' and unknown):
        raise ValueError('give a, b and ν for comparison, two for a slice, ν for ranges or none')
    validate(d, a if a is not None else b if b is not None else 0,
             b if b is not None else a if a is not None else 0, lag if lag is not None else 0,
             'two' if choice == 'compare' else choice, horizontal, lag_sign)
    if type(limit) is not int or limit < 0:
        raise ValueError('expected a nonnegative example limit')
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
    d = F(d)
    pool = [r for r in pool if FINE < d < 1
            and (horizontal == 'hidden' or 'AA' in horizontal_pairs(r[3:]))]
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
    if choice == 'compare':
        return lines + compare(pool, (d, a, b, lag), group, numbers)

    lines.append(f'Saved gaps · {CHOICES[choice]} · λ sign {lag_sign}')
    if lag == 0 and lag_sign in ('negative', 'positive'):
        return lines + ['This answer is impossible with ν = 0.']
    if unknown == 3:
        return lines + conditions(numbers, d, choice, lag_sign)
    if unknown == 2:
        spans = separation(d, lag, set(numbers), choice, lag_sign)
        lines.append(f'ν {lag}    no matches exactly when [a,b] fits in one of these closed ranges')
        lines.append('    '.join(f'[{lo}, {hi}]' for lo, hi in spans))
        if len(spans) > 1:
            lines.append('Keep the ranges separate, even where they meet or overlap.')
        return lines
    if not unknown:
        found, counts = match(pool, (d, a, b, lag), choice, lag_sign, group)
        lines.append(f'[{a}, {b}]    width {b-a}    ν {lag}    {display(counts)}')
        for row, item in found[:limit]:
            if lag_sign == 'reported':
                lines.append('Common answer · ' + sign(item.a.lag))
            lines.extend(details(row, d, item, choice, measurement))
        return lines

    values = [a, b, lag]
    axis = values.index(None)
    fields = ('a', 'b', 'ν')
    lines.append('    '.join(f'{k} {t}' for k, t in zip(fields, values, strict=True) if t is not None))
    for lo, hi, sample in slice_at(d, a, b, lag):
        values[axis] = sample
        if not values[2] and lag_sign in ('positive', 'negative'):
            lines.append('ν {0}    impossible with this sign')
            continue
        _, counts = match(pool, (d, *values), choice, lag_sign, group)
        lines.append(f'{fields[axis]} {label(lo, hi)}    {display(counts)}')
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__,
        epilog='For negative fractions use --a=-1/5. Give ν alone for ranges or omit all for rules.')
    parser.add_argument('--increment', required=True, type=length, help='known spacing δ in µm')
    parser.add_argument('--a', type=length, help='closed lower endpoint of s')
    parser.add_argument('--b', type=length, help='closed upper endpoint of s')
    parser.add_argument('--exact', type=length, help='set both endpoints to this s')
    parser.add_argument('--lag-bound', type=length, help='bound ν on the relative phase')
    parser.add_argument('--lag-sign', choices=SIGNS, help='reported uses any common answer (default)')
    options = parser.add_mutually_exclusive_group()
    options.add_argument('--counts', choices=COUNTS, default='two',
                         help='lower keeps the lower facing count, two adds the upper far count (default)')
    options.add_argument('--compare', action='store_true', help='all choices, answers and minima')
    parser.add_argument('--horizontal', choices=HORIZONTAL, default='hidden')
    parser.add_argument('--problem', choices=PROBLEMS, default='pairs')
    parser.add_argument('--measurement', choices=('position', 'combined'), default='position')
    parser.add_argument('--map', nargs=2, metavar=('NAME', 'WIDTH_MM'))
    parser.add_argument('--order', type=int)
    parser.add_argument('--limit', type=int, default=1, help='maximum examples for a single choice')
    args = parser.parse_args()
    if args.compare and args.lag_sign:
        parser.error('--compare already shows every sign')
    if args.exact is not None:
        if args.a is not None or args.b is not None:
            parser.error('give either --exact or the interval endpoints')
        args.a = args.b = args.exact
    try:
        lines = query(args.increment, args.a, args.b, args.lag_bound,
                      'compare' if args.compare else args.counts, args.lag_sign or 'reported',
                      args.horizontal, args.problem, args.measurement, args.map, args.order, args.limit)
    except (ValueError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    print(*lines, sep='\n')


if __name__ == '__main__':
    main()
