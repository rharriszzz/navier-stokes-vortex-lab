"""Which records can agree for the reported [a,b]? Exact µm, standard library only."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as F
from functools import cache, lru_cache

from .ring_anchors import PROBLEMS
from .ring_arrows_query import DOCS
from .ring_coupling import FINE, HORIZONTAL, read
from .ring_gaps_query import inventory
from .ring_intervals import COUNTS, possible, saved, validate
from .ring_intervals_regions import RULES, TESTS, holds, profile, separation, slice_at
from .ring_lag import horizontal_pairs
from .ring_origin_query import label
from .ring_signs_query import length
from .ring_vertical_query import distinct

CHOICES = {
    'none': 'no reference counts',
    'lower': 'lower facing',
    'two': 'lower facing and upper far',
    'all': 'lower and upper on each side',
}


@cache
def rows(name):
    with (DOCS/'r423'/(name+'.csv')).open(newline='') as stream:
        return tuple(csv.DictReader(stream))


@cache
def geometry():
    return {int(r['geometry']): tuple(map(int, r['drawings'].split())) for r in rows('geometry')}


@cache
def groups():
    """Index the independently verified disjoint maxima by the full geometry list."""
    result = {}
    for r in rows('groups'):
        site = None if r['case'] == 'all' else (r['case'], F(r['width_mm']))
        key = (r['problem'], r['measurement'], r['horizontal'], site,
               tuple(map(int, r['geometries'].split())))
        result[key] = tuple(int(r[k]) for k in ('orders', 'comparisons', 'disjoint'))
    return result


@lru_cache(maxsize=2048)
def constructions(point, choice):
    """Independently of the group, cross-check the endpoint rule with the construction."""
    yes = profile(*point)
    result = {}
    for n, pair in geometry().items():
        item = possible(pair, *point, choice)
        if bool(item) != holds(RULES[n, choice], yes):
            raise ArithmeticError('endpoint rule and construction disagree')
        if item:
            result[n] = item
    return result


def details(row, d, item, choice, measurement):
    name, width, n, i, j, k, l = row
    cells, first, second = item
    lines = [f'{name.title()} {width} mm    order {n}']
    for cell, t, (u, v) in zip(cells, (first, second), ((i, j), (k, l)), strict=True):
        r = read(u, v, d, cell, t)
        steps, start, ref = saved(r, choice)
        lines.append(f'  {u} → {v}    possible offsets in µm    x {r.x}    facing {t.facing}'
                     f'    far {t.far}    s {t.shift}    λ {t.lag}')
        lines.append(f'  recorded steps {steps}    start {start}'
                     + (f'    saved counts {ref}' if ref else ''))
    if measurement == 'combined':
        links = [r for r in rows('circulation') if r['order'] == n]
        if not links:
            raise ArithmeticError('missing signed assignment')
        lines.append('  common signed changes in mm²/s, rounded for display')
        for link in links:
            u, w = (float(F(link[k+'_mm2_s'])) for k in ('facing', 'far'))
            lines.append(f"    link {link['link']}    product {link['product']}"
                         f"    facing {u:.9g}    far {w:.9g}")
    return lines


def match(pool, point, choice, group):
    items = constructions(point, choice)
    by_pair = {geometry()[g]: t for g, t in items.items()}
    found = [(r, by_pair[r[3:]]) for r in pool if r[3:] in by_pair]
    n = distinct(r for r, _ in found)
    if group is None:  # One specified order can contribute at most one comparison.
        disjoint = n
    else:
        orders, comparisons, disjoint = groups()[*group, tuple(items)]
        if (len(found), n) != (orders, comparisons):
            raise ArithmeticError('group counts disagree')
    return found, f'orders {len(found)}    comparisons {n}    disjoint {disjoint}'


def condition(rule, d):
    """Substitute the spacing and omit impossible or automatic tests on the box."""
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


def conditions(pool, d, choice):
    index = {pair: n for n, pair in geometry().items()}
    counts = Counter(condition(RULES[index[row[3:]], choice], d) for row in pool)
    counts.pop('', None)
    if not counts:
        return ['No conflict for any interval and lag bound.']
    lines = [f'−{d/2} ≤ a ≤ b ≤ {d/2}    0 < ν ≤ {d/2}    zero ν gives none',
             'Add each applicable line once. Check each “and” group before “or”.']
    return lines + [f'  {n} if {rule}' for rule, n in counts.items()]


def query(d, a=None, b=None, lag=None, choice='two', horizontal='hidden',
          problem='pairs', measurement='position', site=None, order=None, limit=1):
    """Give all three values for records, two for a slice or none for exact conditions."""
    unknown = (a, b, lag).count(None)
    if unknown == 2 or (choice == 'compare' and unknown):
        raise ValueError('give a, b and ν for a comparison, two for a slice or none for rules')
    validate(d, a if a is not None else b if b is not None else 0,
             b if b is not None else a if a is not None else 0, lag if lag is not None else 0,
             'two' if choice == 'compare' else choice, horizontal)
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
    scope = f'{site[0].title()} {site[1]} mm · ' if site else ''
    if order is not None:
        scope += f'order {order} · '
    total = len(ids) if order is None else 1
    lines = [f'{problem} · {measurement} · spacing {d} µm · x {horizontal} · {scope}eligible orders {total}',
             'Both starts and four movements · centers at −s · λ hidden · lengths in µm']
    if not ids:
        return lines + ['No signed circulation link on this map.']
    if choice == 'compare':
        lines.append(f'[{a}, {b}]    width {b-a}    ν {lag}')
        for key, name in CHOICES.items():
            _, counts = match(pool, (d, a, b, lag), key, group)
            lines.append(f'{key:<7} {name:<30}    {counts}')
        return lines

    lines.append('Saved gaps · ' + CHOICES[choice])
    if unknown == 3:
        if pool and problem == 'pairs' and site is None and order is None:
            spans = separation(d, choice, measurement)
            parts = [f'[{lo}, {hi}]' for lo, hi in spans]
            lines.append('For ν > 0, zero conflicts exactly when [a,b] fits inside '
                         + ('one of these ranges' if len(parts) > 1 else parts[0]))
            if len(parts) > 1:
                lines.append('    ' + '    '.join(parts))
                lines.append('Keep the ranges separate, even where they meet or overlap.')
        return lines + conditions(pool, d, choice)
    if not unknown:
        found, counts = match(pool, (d, a, b, lag), choice, group)
        lines.append(f'[{a}, {b}]    width {b-a}    ν {lag}    {counts}')
        for row, item in found[:limit]:
            lines.extend(details(row, d, item, choice, measurement))
        return lines

    values = [a, b, lag]
    axis = values.index(None)
    fields = ('a', 'b', 'ν')
    lines.append('    '.join(f'{k} {t}' for k, t in zip(fields, values, strict=True) if t is not None))
    for lo, hi, sample in slice_at(d, a, b, lag):
        values[axis] = sample
        _, counts = match(pool, (d, *values), choice, group)
        lines.append(f'{fields[axis]} {label(lo, hi)}    {counts}')
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__,
        epilog='For negative fractions use --a=-1/5. Omit one of a, b, ν for a slice or all for rules.')
    parser.add_argument('--increment', required=True, type=length, help='known spacing δ in µm')
    parser.add_argument('--a', type=length, help='closed lower endpoint of s')
    parser.add_argument('--b', type=length, help='closed upper endpoint of s')
    parser.add_argument('--exact', type=length, help='set both endpoints to this s')
    parser.add_argument('--lag-bound', type=length, help='bound ν on the local phase difference')
    options = parser.add_mutually_exclusive_group()
    options.add_argument('--counts', choices=COUNTS, default='two',
                         help='lower means lower facing, two adds upper far (default)')
    options.add_argument('--compare', action='store_true', help='show totals for all four choices')
    parser.add_argument('--horizontal', choices=HORIZONTAL, default='hidden')
    parser.add_argument('--problem', choices=PROBLEMS, default='pairs')
    parser.add_argument('--measurement', choices=('position', 'combined'), default='position')
    parser.add_argument('--map', nargs=2, metavar=('NAME', 'WIDTH_MM'))
    parser.add_argument('--order', type=int)
    parser.add_argument('--limit', type=int, default=1, help='maximum examples for a single choice')
    args = parser.parse_args()
    if args.exact is not None:
        if args.a is not None or args.b is not None:
            parser.error('give either --exact or the interval endpoints')
        args.a = args.b = args.exact
    try:
        lines = query(args.increment, args.a, args.b, args.lag_bound,
                      'compare' if args.compare else args.counts, args.horizontal,
                      args.problem, args.measurement, args.map, args.order, args.limit)
    except (ValueError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    print(*lines, sep='\n')


if __name__ == '__main__':
    main()
