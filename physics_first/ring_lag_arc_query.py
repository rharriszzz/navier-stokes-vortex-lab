"""Which readings can agree within a closed calibration arc? Spacing fixed at 0.8 µm."""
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
from .ring_lag_arc import D, H, MODES, COUNTS, bands, possible, validate
from .ring_lag_arc_regions import limits, segments
from .ring_lag_sign_query import display
from .ring_signs_query import length
from .ring_vertical_query import distinct

VIEWS = ('compare', 'radii', 'onsets', 'bands', 'segments')
GUIDE = ('Exact fixes both lags at ℓ. Union permits any common lag in the arc.',
         'Arc permits different lags in the same arc. Each comparison counts once.')
HEADER = 'record       none     lower       two       all    least counts'


@cache
def groups():
    """Index independently certified disjoint maxima by the full unfiltered geometry set."""
    result = {}
    with (DOCS/'r426/groups.csv').open(newline='') as stream:
        for r in csv.DictReader(stream):
            site = None if r['case'] == 'all' else (r['case'], F(r['width_mm']))
            key = (r['problem'], r['measurement'], r['horizontal'], site,
                   tuple(map(int, r['geometries'].split())))
            result[key] = tuple(int(r[k]) for k in ('orders', 'comparisons', 'disjoint'))
    return result


def select(pool, group, mask):
    pairs = {geometry()[n] for n in mask}
    found = [r for r in pool if r[3:] in pairs]
    counts = (len(found), distinct(found))
    if group is None:
        return found, (*counts, counts[1])  # A single order.
    totals = groups()[*group, mask]
    if counts != totals[:2]:
        raise ArithmeticError('group counts disagree')
    return found, totals


@lru_cache(maxsize=4096)
def masks(a, b, ell, eta, key):
    """Compute all three answers before filtering by scope."""
    decisions = {n: limits(n, pair, a, b, ell, key).decisions(eta)
                 for n, pair in geometry().items()}
    return {m: tuple(n for n, bits in decisions.items() if bits[i]) for i, m in enumerate(MODES)}


def slices(numbers, a, b, ell):
    """Zero stands alone. Positive thresholds remain in the piece on their left."""
    cuts = {F(0), H}
    for n in set(numbers):
        for key in COUNTS:
            info = limits(n, geometry()[n], a, b, ell, key)
            cuts.update(t.radius for t in (info.union, info.arc) if t)
    yield '{0}', F(0)
    for lo, hi in pairwise(sorted(cuts)):
        yield f'({lo}, {hi}]', hi


def comparison(pool, group, a, b, ell, pieces):
    lines = [*GUIDE, 'Cells show comparisons / maximum disjoint. Orders equal comparisons here.',
             'Save lower facing first, then add upper far. Fail means four still leave a match.']
    for label, r in pieces:
        lines.extend((f'η {label}', HEADER))
        for mode in MODES:
            least = 'fail'
            cells = []
            for key, fields in COUNTS.items():
                _, (orders, count, disjoint) = select(pool, group, masks(a, b, ell, r, key)[mode])
                if orders != count:
                    raise ArithmeticError('two orders for one comparison')
                if not count and least == 'fail':
                    least = len(fields)
                cells.append(f'{count}/{disjoint}')
            lines.append(f'{mode:<7}'+''.join(f'{s:>10}' for s in cells)+f'    {least}')
    return lines


def by_geometry(numbers, a, b, ell, eta, choice, mode):
    if not numbers:
        return ['No match at any offset or radius.']
    if mode == 'onsets':
        lines = ['Conditions on η for a match. Arc only gives the radii missed by union.']
    elif mode == 'bands':
        lines = ['Matching measured offsets ℓ. A square bracket includes the endpoint.']
    else:
        lines = ['Union must hit an exact band. Arc can also cross a segment listed below.',
                 'Extend strictly past both ends in one lift. A single point must be crossed.']
    for n, weight in sorted(Counter(numbers).items()):
        pair = geometry()[n]
        lines.append(f'geometry {n}    comparisons {weight}')
        if mode == 'onsets':
            info = limits(n, pair, a, b, ell, choice)
            extra = info.strict()
            label = f'({extra[0]}, {extra[1]}]' if extra else 'none'
            lines.append(f'  union {info.union or "never"}    arc {info.arc or "never"}    arc only {label}')
        elif mode == 'bands':
            for label in MODES:
                values = ' '.join(map(str, bands(pair, a, b, eta, choice, label)))
                lines.append(f'  {label} {values or "none"}')
        else:
            values = ' '.join(map(str, bands(pair, a, b, 0, choice)))
            extra = ' '.join(f'[{lo},{hi}]' for lo, hi in segments(n, a, b, choice))
            lines.extend((f'  exact {values or "none"}', f'  cross {extra or "none"}'))
    return lines


def query(a, b, ell=None, eta=None, choice='two', mode='arc', horizontal='hidden',
          problem='pairs', measurement='position', site=None, order=None, limit=1):
    """Compare one arc or show the complete decisions as its radius or center varies."""
    if mode not in (*MODES, *VIEWS):
        raise ValueError('unknown comparison')
    if (ell is None) != (mode in ('bands', 'segments')):
        raise ValueError('give ℓ except for --bands or --segments')
    if (eta is None) != (mode in ('radii', 'onsets', 'segments')):
        raise ValueError('give η except for --radii, --onsets or --segments')
    if type(limit) is not int or limit < 0:
        raise ValueError('expected a nonnegative example limit')
    validate(a, b, 0 if ell is None else ell, 0 if eta is None else eta, choice, horizontal=horizontal)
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
    scope = f'{site[0].title()} {site[1]} mm · ' if site else ''
    if order is not None:
        scope += f'order {order} · '
    total = len(ids) if order is None else 1
    lines = [f'{problem} · {measurement} · spacing 0.8 µm · x {horizontal} · {scope}eligible orders {total}',
             'Both starts and four movements · centers at −s · ℓ measures far minus facing · lengths in µm']
    if not ids:
        return lines + ['No signed circulation link on this map.']
    report = f's in [{a}, {b}]'
    if ell is not None:
        ell = F(ell)
        report += f'    ℓ {ell}'
    if eta is not None:
        eta = F(eta)
        report += f'    radius η {eta}'
    lines.append(report)
    if mode in ('compare', 'radii'):
        pieces = slices(numbers, a, b, ell) if mode == 'radii' else [(str(eta), eta)]
        return lines + comparison(pool, group, a, b, ell, pieces)
    lines.append(f'Saved gaps · {CHOICES[choice]}')
    if mode in VIEWS:
        return lines + by_geometry(numbers, a, b, ell, eta, choice, mode)
    found, counts = select(pool, group, masks(a, b, ell, eta, choice)[mode])
    lines.append(f'{mode}    {display(counts)}')
    for row in found[:limit]:
        item = possible(row[3:], a, b, ell, eta, choice, mode, horizontal)
        if not item:
            raise ArithmeticError('missing example')
        lines.extend(details(row, D, item, choice, measurement))
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__,
        epilog='Use --offset=-2/5 for a half step. Use --radius 0 for an exact measurement.')
    parser.add_argument('--a', type=length, help='closed lower endpoint of s')
    parser.add_argument('--b', type=length, help='closed upper endpoint of s')
    parser.add_argument('--exact', type=length, help='fix the center shift s, independent of --offset')
    parser.add_argument('--offset', type=length, help='measured ℓ in [−0.4,0.4) µm')
    parser.add_argument('--radius', type=length, help='closed circular error radius η in [0,0.4] µm')
    parser.add_argument('--counts', choices=COUNTS, help='default two, lower facing and upper far')
    options = parser.add_mutually_exclusive_group()
    options.add_argument('--mode', choices=MODES, default='arc', help='exact uses ℓ, union requires one common lag, arc allows two (default)')
    for mode, help_text in zip(VIEWS, (
        'compare all counts and minima', 'all counts at every radius, omit η',
        'first matches per geometry, omit η', 'matching measured offsets, omit ℓ',
        'exact bands and segments to cross, omit ℓ and η'), strict=True):
        options.add_argument('--'+mode, dest='mode', action='store_const', const=mode, help=help_text)
    parser.add_argument('--horizontal', choices=HORIZONTAL, default='hidden')
    parser.add_argument('--problem', choices=PROBLEMS, default='pairs')
    parser.add_argument('--measurement', choices=('position', 'combined'), default='position')
    parser.add_argument('--map', nargs=2, metavar=('NAME', 'WIDTH_MM'))
    parser.add_argument('--order', type=int)
    parser.add_argument('--limit', type=int, default=1, help='maximum examples for a single choice')
    args = parser.parse_args()
    if args.counts and args.mode in ('compare', 'radii'):
        parser.error('comparison already shows all four choices')
    if args.exact is not None:
        if args.a is not None or args.b is not None:
            parser.error('give either --exact or the two interval endpoints')
        args.a = args.b = args.exact
    try:
        lines = query(args.a, args.b, args.offset, args.radius, args.counts or 'two', args.mode,
                      args.horizontal, args.problem, args.measurement, args.map, args.order, args.limit)
    except (ValueError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    print(*lines, sep='\n')


if __name__ == '__main__':
    main()
