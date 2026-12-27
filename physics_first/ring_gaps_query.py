"""Explore fixed gap choices and construct conflicting records. Exact µm, standard library only."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as F
from functools import cache, lru_cache

from .ring_anchors import PROBLEMS
from .ring_arrows_query import DOCS
from .ring_coupling import FINE, HORIZONTAL, read
from .ring_gaps import CHOICES, MODES, SIGNS, cost, possible, saved, validate
from .ring_gaps_regions import expression, profile, slice_at, square
from .ring_lag import directions, horizontal_pairs
from .ring_origin_query import label
from .ring_rounding_query import select
from .ring_signs_query import length
from .ring_signs_regions import holds
from .ring_vertical_query import distinct


@cache
def rules():
    folder = DOCS/'r422'
    with (folder/'geometry.csv').open(newline='') as f:
        pairs = {r['geometry']: tuple(map(int, r['drawings'].split())) for r in csv.DictReader(f)}
    with (folder/'rules.csv').open(newline='') as f:
        return {(pairs[r['geometry']], r['facing'], r['far'], r['shift_sign']): r['rule']
                for r in csv.DictReader(f)}


@lru_cache(maxsize=48)
def inventory(problem, measurement, site):
    """Read the earlier orders and select by circulation before testing positions."""
    rows = select(DOCS/'r405', problem, measurement, site)
    return frozenset(r[2] for r in rows), tuple(r for r in rows if directions(r[3:]))


def describe(row, d, item, facing, far, measurement):
    site, width, n, i, j, k, l = row
    cells, a, b = item
    lines = [f'{site.title()} {width} mm    order {n}']
    for cell, t, (u, v) in zip(cells, (a, b), ((i, j), (k, l)), strict=True):
        reading = read(u, v, d, cell, t)
        steps, start, sign, f, g = saved(reading, t, facing, far)
        lines.append(f'  {u} → {v}    construction in µm    x {reading.x}    facing {t.facing}'
                     f'    far {t.far}    s {t.shift}    λ {t.lag}')
        lines.append(f'  recorded steps {steps}    start {start}    s {sign}'
                     + (f'    facing {facing} {f}' if f else '')
                     + (f'    far {far} {g}' if g else ''))
    if measurement == 'combined':
        with (DOCS/'r422'/'circulation.csv').open(newline='') as f:
            links = [r for r in csv.DictReader(f) if r['order'] == n]
        if not links:
            raise ArithmeticError('missing signed assignment')
        lines.append('  common signed changes in mm²/s, rounded for display')
        for link in links:
            u, w = (float(F(link[k+'_mm2_s'])) for k in ('facing', 'far'))
            lines.append(f"    link {link['link']}    product {link['product']}"
                         f"    facing {u:.9g}    far {w:.9g}")
    return lines


def condition(rule, d):
    """Drop redundant tests after fixing the spacing, including impossible alternatives."""
    labels = tuple(sorted(set(square(d))-{'off'}))
    valid = frozenset(k for k in labels if holds(rule, k))
    if not valid:
        return None
    reduced = expression(labels, valid)
    if reduced == 'always':
        return 'for any positive bounds'
    w = 1-d
    names = {'R': f'ρ > {w}', 'L': f'ν > {w}', 'U': f'ρ > {2*w}', 'V': f'ν > {2*w}',
             'T': f'ρ + ν > {d-w}', 'P': f'ρ > {d-2*w}'}
    return 'if ' + ' or '.join(' and '.join(names[c] for c in t) for t in reduced.split('|'))


def matched(pool, d, r, v, facing, far, sx, horizontal):
    """Cross-check every count against the continuous rule at the requested values."""
    found = []
    for row in pool:
        pair = row[3:]
        item = possible(pair, d, r, v, facing, far, sx, horizontal)
        if bool(item) != holds(rules()[pair, facing, far, sx], profile(d, r, v)):
            raise ArithmeticError('reference rule and construction disagree')
        if item:
            found.append((row, item))
    return found


def matrix_lines(pool, d, r, v, sx, horizontal):
    """Count comparisons for each fixed choice, with both counts charged separately."""
    counts = {}
    for f, b in CHOICES:
        found = matched(pool, d, r, v, f, b, sx, horizontal)
        counts[f, b] = distinct(row for row, _ in found)
    lines = [f'ρ {r}    ν {v}    comparisons by facing row and far column',
             'facing / far' + ''.join(f'{b:>8}' for b in MODES)]
    for f in MODES:
        lines.append(f'{f:<12}' + ''.join(f'{counts[f, b]:8d}' for b in MODES))
    best = min((sum(cost(*k)) for k, n in counts.items() if n == 0), default=None)
    if best is None:
        return lines + ['No choice separates these records.']
    lines.append(f'Fewest saved gap answers    {best}')
    for k, n in counts.items():
        c, e = cost(*k)
        if n == 0 and c+e == best:
            lines.append(f'  facing {k[0]}    far {k[1]}    counts {c}    equality answers {e}')
    return lines


def query(d, radius=None, lag=None, facing='none', far='none', shift_sign='reported',
          horizontal='hidden', problem='pairs', measurement='position', site=None,
          order=None, limit=1, matrix=False):
    """Give neither bound for rules, one for a slice, both for constructions or a matrix."""
    validate(d, 0 if radius is None else radius, 0 if lag is None else lag, facing, far,
             shift_sign, horizontal)
    if type(limit) is not int or limit < 0:
        raise ValueError('expected a nonnegative example limit')
    if site is not None:
        if (not isinstance(site, (list, tuple)) or len(site) != 2 or not isinstance(site[0], str)
                or not site[0]
                or type(site[1]) not in (str, int, F)):
            raise ValueError('expected a map name and an exact width')
        site = (site[0], F(site[1]))
    if matrix and (radius is None or lag is None or (facing, far) != ('none', 'none')):
        raise ValueError('a matrix needs both bounds and no preselected gaps')
    d = F(d)
    ids, rows = inventory(problem, measurement, site)
    if order is not None:
        if type(order) is not int or str(order) not in ids:
            raise ValueError('order outside selection')
        rows = [row for row in rows if row[2] == str(order)]
    total = len(ids) if order is None else 1
    scope = f'{site[0].title()} {site[1]} mm · ' if site else ''
    if order is not None:
        scope += f'order {order} · '
    lines = [f'{problem} · {measurement} · spacing {d} µm · x {horizontal} · {scope}eligible orders {total}',
             f'both starts · s sign {shift_sign} · λ hidden · bounds in µm'
             + ('' if matrix else f' · facing {facing} · far {far}')]
    if not ids:
        return lines + ['No signed circulation link on this map.']
    pool = [row for row in rows if FINE < d < 1
            and (horizontal == 'hidden' or 'AA' in horizontal_pairs(row[3:]))]
    if matrix:
        return lines + matrix_lines(pool, d, radius, lag, shift_sign, horizontal)
    if radius is None and lag is None:
        counts = Counter()
        for rule, n in Counter(rules()[row[3:], facing, far, shift_sign] for row in pool).items():
            text = condition(rule, d)
            if text:
                counts[text] += n
        if not counts:
            return lines + ['No conflict for any allowed bounds.']
        lines.append(f'For 0 < ρ, ν ≤ {d/2}, add the comparisons on every applicable line.'
                     ' Either zero gives none.')
        for text, n in sorted(counts.items()):
            lines.append(f'  {n} {"comparison" if n == 1 else "comparisons"} {text}')
        return lines

    if radius is None:
        points = ((a, b, r, lag, lag, lag) for a, b, r in slice_at(d, lag, 'radius'))
    elif lag is None:
        points = ((radius, radius, radius, a, b, v) for a, b, v in slice_at(d, radius, 'lag'))
    else:
        points = [(radius, radius, radius, lag, lag, lag)]
    for left, right, r, low, high, v in points:
        found = matched(pool, d, r, v, facing, far, shift_sign, horizontal)
        count = distinct(row for row, _ in found)
        lines.append(f'ρ {label(left, right)}    ν {label(low, high)}'
                     f'    orders {len(found)}    comparisons {count}')
        if radius is not None and lag is not None:
            for row, item in found[:limit]:
                lines.extend(describe(row, d, item, facing, far, measurement))
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--increment', required=True, type=length, help='δ in µm')
    parser.add_argument('--radius', type=length, help='bound ρ on the center shift in µm')
    parser.add_argument('--lag-bound', type=length, help='bound ν on the phase difference in µm')
    parser.add_argument('--matrix', action='store_true', help='compare all 25 choices at both bounds')
    for side in ('facing', 'far'):
        parser.add_argument('--'+side, choices=MODES, default='none', help='saved gap information')
    parser.add_argument('--shift-sign', choices=SIGNS, default='reported',
                        help='sign of s for centers at −s, reported allows any common answer')
    parser.add_argument('--horizontal', choices=HORIZONTAL, default='hidden')
    parser.add_argument('--problem', choices=PROBLEMS, default='pairs')
    parser.add_argument('--measurement', choices=('position', 'combined'), default='position')
    parser.add_argument('--map', nargs=2, metavar=('NAME', 'WIDTH_MM'))
    parser.add_argument('--order', type=int)
    parser.add_argument('--limit', type=int, default=1, help='maximum examples with both bounds given')
    args = parser.parse_args()
    try:
        lines = query(args.increment, args.radius, args.lag_bound, args.facing, args.far,
                      args.shift_sign, args.horizontal, args.problem, args.measurement, args.map,
                      args.order, args.limit, args.matrix)
    except (ValueError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    print(*lines, sep='\n')


if __name__ == '__main__':
    main()
