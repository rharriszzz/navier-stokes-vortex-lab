"""Choose reference counts before reading the far minus facing offset on a 0.8 µm grid."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as F
from functools import cache, lru_cache
from itertools import pairwise

from .ring_anchors import PROBLEMS
from .ring_arrows_query import DOCS
from .ring_coupling import HORIZONTAL
from .ring_exact_lag import eligible
from .ring_gaps_query import inventory
from .ring_intervals_query import CHOICES, details, geometry
from .ring_lag_plan import COUNTS, D, H, MODES, possible, validate
from .ring_lag_plan_regions import bound_cuts, first, limits
from .ring_lag_sign_query import display
from .ring_signs_query import length
from .ring_vertical_query import distinct

VIEWS = ('compare', 'radii', 'bounds', 'onsets')
HEADER = 'record       none     lower       two       all    least counts'
GUIDE = ('Value saves the exact offset. Reading allows circular error η.',
         'Sign saves only the exact sign. Hidden keeps only the independent bound ν.',
         'Cells show possible matches / maximum disjoint. A match needs one common report.',
         'Save lower facing first, then add upper far. Fail means four still allow a match.')


def show(value):
    """Use short decimals when exact, otherwise a fraction."""
    scaled = F(value)*10**6
    if scaled.denominator != 1:
        return str(value)
    whole, tail = divmod(abs(int(scaled)), 10**6)
    return ('-' if value < 0 else '') + f'{whole}.{tail:06d}'.rstrip('0').rstrip('.')


def threshold(t):
    return 'never' if not t else ('≥' if t.attained else '>')+show(t.radius)


@cache
def groups():
    """Use the R427 matching and cover table for the complete geometry set."""
    result = {}
    with (DOCS/'r427/groups.csv').open(newline='') as stream:
        for r in csv.DictReader(stream):
            site = None if r['case'] == 'all' else (r['case'], F(r['width_mm']))
            key = (r['problem'], r['measurement'], r['horizontal'], site,
                   tuple(map(int, r['geometries'].split())))
            result[key] = tuple(int(r[k]) for k in ('orders', 'comparisons', 'disjoint'))
    return result


def select(pool, group, mask):
    pairs = {geometry()[n] for n in mask}
    found = [r for r in pool if r[3:] in pairs]
    counts = len(found), distinct(found)
    if group is None:
        return found, (*counts, counts[1])  # A single order.
    totals = groups()[*group, mask]
    if counts != totals[:2]:
        raise ArithmeticError('group counts disagree')
    return found, totals


@lru_cache(maxsize=4096)
def masks(a, b, nu, eta):
    """Filter by the scope only after computing all 28 decisions in each mode."""
    result = {}
    for key in COUNTS:
        values = {n: limits(n, a, b, nu, key).decisions(eta) for n in sorted(geometry())}
        for i, mode in enumerate(MODES):
            result[mode, key] = tuple(n for n, bits in values.items() if bits[i])
    return result


def pieces(numbers, a, b, nu, eta):
    """Show zero separately, then only changes to the selected geometry sets."""
    pool = set(numbers)
    if nu is None:
        cuts = bound_cuts(a, b)
        axis = 'ν'
    else:
        cuts = sorted({F(0), H} | {t.radius for n in pool for key in COUNTS
                                    if (t := limits(n, a, b, nu, key).onset)})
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


def comparison(pool, group, a, b, sections):
    lines = list(GUIDE)
    for label, v, r in sections:
        answer = masks(a, b, v, r)
        if label:
            lines.append(label)
        lines.append(HEADER)
        for mode in MODES:
            cost = 'fail'
            cells = []
            for key, fields in COUNTS.items():
                _, (orders, count, disjoint) = select(pool, group, answer[mode, key])
                if orders != count:
                    raise ArithmeticError('two orders for one comparison')
                if not count and cost == 'fail':
                    cost = len(fields)
                cells.append(f'{count}/{disjoint}')
            lines.append(f'{mode:<7}'+''.join(f'{s:>10}' for s in cells)+f'    {cost}')
    return lines


def onsets(numbers, a, b, nu):
    lines = ['Condition on η for a match. > excludes equality. ≥ includes equality.',
             'Selection or geometry     ' + ''.join(f'{key:>12}' for key in COUNTS)]
    scopes = [('selection', numbers)]
    scopes.extend((f'{n} × {count}', [n]) for n, count in sorted(Counter(numbers).items()))
    for label, pool in scopes:
        tests = [threshold(first(pool, a, b, nu, key)) for key in COUNTS]
        lines.append(f'{label:<26}' + ''.join(f'{t:>12}' for t in tests))
    return lines


def query(a, b, nu=None, eta=None, choice='two', mode='reading', horizontal='hidden',
          problem='pairs', measurement='position', site=None, order=None, limit=1):
    """Inspect a single measurement, compare choices, or vary ν or η over its full range."""
    if mode not in (*MODES, *VIEWS):
        raise ValueError('unknown comparison')
    if (nu is None) != (mode == 'bounds'):
        raise ValueError('give --bound except for --bounds')
    if (eta is not None) != (mode in ('compare', 'reading', 'bounds')):
        raise ValueError('give --radius for a reading, --compare or --bounds only')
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
        candidates = [r for r in candidates if r[2] == str(order)]
    pool = [r for r in candidates if eligible(r[3:], D, horizontal)]
    index = {pair: n for n, pair in geometry().items()}
    numbers = tuple(index[r[3:]] for r in pool)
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
        return lines + comparison(pool, group, a, b, sections)

    if eta is None:
        eta = F(0)
    found, counts = select(pool, group, masks(a, b, nu, eta)[mode, choice])
    lines.extend((f'Saved gaps · {CHOICES[choice]}', f'{mode}    {display(counts)}'))
    if mode == 'reading':
        lines.append('Match for at least one reading.' if found else 'Separated for every reading.')
        t = first(numbers, a, b, nu, choice)
        lines.append(f'A match requires η {threshold(t)}.' if t else 'No radius admits a match.')
    for row in found[:limit]:
        example = possible(row[3:], a, b, nu, eta, choice, mode, horizontal)
        if not example:
            raise ArithmeticError('missing construction')
        if example.ell is not None:
            lines.append(f'Common reading ℓ {show(example.ell)} µm')
        lines.extend(details(row, D, example.marks, choice, measurement))
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__, epilog='Use --exact=-3/10 for a negative fraction.')
    parser.add_argument('--a', type=length, help='closed lower endpoint of s')
    parser.add_argument('--b', type=length, help='closed upper endpoint of s')
    parser.add_argument('--exact', type=length, help='fix the center shift s')
    parser.add_argument('--bound', '--lag-bound', type=length, help='independent |λ| bound ν in [0,0.4] µm')
    parser.add_argument('--radius', type=length, help='closed circular error η in [0,0.4] µm')
    parser.add_argument('--counts', choices=COUNTS, help='default two, lower facing and upper far')
    options = parser.add_mutually_exclusive_group()
    options.add_argument('--mode', choices=MODES, default='reading', help='choose an instrument')
    for mode, help_text in zip(VIEWS, (
        'compare all choices and instruments', 'vary η, omit --radius',
        'vary ν, omit --bound', 'first matches by choice, omit --radius'), strict=True):
        options.add_argument('--'+mode, dest='mode', action='store_const', const=mode, help=help_text)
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
