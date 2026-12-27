"""Check reported directions and recover matching records. Exact µm, standard library only."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as F
from functools import cache

from .ring_anchors import PROBLEMS
from .ring_arrows_query import DOCS
from .ring_coupling import FINE, HORIZONTAL, KEPT, read
from .ring_lag import directions, horizontal_pairs
from .ring_origin_query import label
from .ring_rounding_query import select
from .ring_signs import SIGNS, possible, sign, validate
from .ring_signs_regions import holds, profile, slice_at
from .ring_vertical_query import distinct


@cache
def rules():
    """Map the seven ordered drawing combinations to the verified continuous rules."""
    folder = DOCS/'r421'
    with (folder/'geometry.csv').open(newline='') as f:
        drawings = {r['geometry']: tuple(map(int, r['drawings'].split())) for r in csv.DictReader(f)}
    with (folder/'rules.csv').open(newline='') as f:
        return {(drawings[r['geometry']], r['kept'], r['gaps'] == '1', r['shift_sign'], r['lag_sign']):
                r['rule'] for r in csv.DictReader(f)}


def describe(row, d, item, kept, gaps, sx, sy):
    site, width, n, i, j, k, l = row
    x, a, b = item
    lines = [f'{site.title()} {width} mm    order {n}    x cells {x}']
    for cell, t, (u, v) in zip(x, (a, b), ((i, j), (k, l)), strict=True):
        reading = read(u, v, d, cell, t)
        steps, start, ref = reading.saved(kept, gaps)
        signs = [f'{name} {sign(val)}' for name, mode, val in (('s', sx, t.shift), ('λ', sy, t.lag))
                 if mode != 'hidden']
        lines.append(f'  {u} → {v}    construction in µm    x {reading.x}    facing {t.facing}'
                     f'    far {t.far}    s {t.shift}    λ {t.lag}')
        lines.append(f'  recorded steps {steps}    start {start}'
                     + (f'    gaps {ref}' if gaps else '')
                     + (f'    {", ".join(signs)}' if signs else ''))
    return lines


def condition(rule, d):
    """Render an exact allowance condition with the selected spacing substituted."""
    w = 1-d
    names = {'R': f'ρ > {w}', 'L': f'ν > {w}', 'S': f'ρ + ν > {w}',
             'T': f'ρ + ν > {d-w}', 'U': f'ρ > {2*w}', 'V': f'ν > {2*w}'}
    if rule == 'always':
        return 'any positive allowances'
    if rule == 'never':
        return 'none'
    return ' or '.join(' and '.join(names[x] for x in term) for term in rule.split('|'))


def query(d, radius=None, lag=None, kept='difference', gaps=False, horizontal='hidden',
          shift_sign='hidden', lag_sign='hidden', problem='pairs', measurement='position',
          site=None, order=None, limit=1):
    """Specify both bounds for examples, one for a slice, neither for the complete rules."""
    validate(d, 0 if radius is None else radius, 0 if lag is None else lag, kept, gaps,
             horizontal, shift_sign, lag_sign)
    d = F(d)
    if type(limit) is not int or limit < 0:
        raise ValueError('expected a nonnegative example limit')
    if site is not None and (len(site) != 2 or not site[0]):
        raise ValueError('expected a map name and width')
    rows = select(DOCS/'r405', problem, measurement, site)
    if order is not None:
        if type(order) is not int or order < 1:
            raise ValueError('expected a positive order number')
        rows = [r for r in rows if r[2] == str(order)]
        if not rows:
            raise ValueError('order outside selection')
    lines = [f'{problem} · {measurement} · spacing {d} µm · x {horizontal} · eligible orders {len(rows)}',
             f'start {kept} · gaps {"both sides" if gaps else "omitted"} · '
             f's sign {shift_sign} · λ sign {lag_sign} · bounds in µm']
    if not rows:
        return lines + ['No signed circulation link on this map.']

    options = (kept, gaps, horizontal, shift_sign, lag_sign)
    pool = []
    if FINE < d < 1:
        for row in rows:
            pair = row[3:]
            if not directions(pair) or (horizontal == 'known' and 'AA' not in horizontal_pairs(pair)):
                continue
            pool.append((row, rules()[pair, kept, gaps, shift_sign, lag_sign]))

    if radius is None and lag is None:
        counts = Counter(rule for _, rule in pool if holds(rule, profile(d, d/2, d/2)))
        if not counts:
            return lines + ['No conflict for any allowed bounds.']
        lines.append(f'For 0 < ρ, ν ≤ {d/2}, add the comparisons on every applicable line.'
                     ' Either zero gives none.')
        for rule, count in sorted(counts.items()):
            noun = 'comparison' if count == 1 else 'comparisons'
            join = 'for' if rule == 'always' else 'if'
            lines.append(f'  {count} {noun} {join} {condition(rule, d)}')
        return lines

    if radius is None:
        points = ((a, b, r, lag, lag, lag) for a, b, r in slice_at(d, lag))
    elif lag is None:
        points = ((radius, radius, radius, a, b, v) for a, b, v in slice_at(d, radius))
    else:
        points = [(radius, radius, radius, lag, lag, lag)]
    for left, right, r, low, high, v in points:
        found = []
        for row, rule in pool:
            item = possible(row[3:], d, r, v, *options)
            if bool(item) != holds(rule, profile(d, r, v)):
                raise ArithmeticError('sign rule and construction disagree')
            if item:
                found.append((row, item))
        count = distinct(row for row, _ in found)
        lines.append(f'ρ {label(left, right)}    ν {label(low, high)}'
                     f'    orders {len(found)}    comparisons {count}')
        if radius is not None and lag is not None:
            for row, item in found[:limit]:
                lines.extend(describe(row, d, item, kept, gaps, shift_sign, lag_sign))
    return lines


def length(text):
    try:
        return F(text)
    except (ValueError, ZeroDivisionError) as exc:
        raise argparse.ArgumentTypeError('expected a decimal or fraction in µm') from exc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--increment', type=length, required=True, help='δ in µm')
    parser.add_argument('--radius', type=length, help='bound ρ on |s| in µm')
    parser.add_argument('--lag-bound', type=length, help='bound ν on |λ| in µm')
    parser.add_argument('--keep', choices=KEPT, default='difference')
    parser.add_argument('--gaps', action='store_true', help='save both ordered gaps on each side')
    parser.add_argument('--horizontal', choices=HORIZONTAL, default='hidden')
    for name, meaning in (('shift', 's, with both centers at −s'),
                          ('lag', 'λ, far minus facing in [−δ/2, δ/2)')):
        parser.add_argument(f'--{name}-sign', choices=SIGNS, default='hidden',
                            help=f'{meaning}. Use reported for any common answer.')
    parser.add_argument('--problem', choices=PROBLEMS, default='pairs')
    parser.add_argument('--measurement', choices=('position', 'combined'), default='position')
    parser.add_argument('--map', nargs=2, metavar=('NAME', 'WIDTH_MM'))
    parser.add_argument('--order', type=int)
    parser.add_argument('--limit', type=int, default=1)
    args = parser.parse_args()
    try:
        lines = query(args.increment, args.radius, args.lag_bound, args.keep, args.gaps,
                      args.horizontal, args.shift_sign, args.lag_sign, args.problem,
                      args.measurement, args.map, args.order, args.limit)
    except (ValueError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    print(*lines, sep='\n')


if __name__ == '__main__':
    main()
