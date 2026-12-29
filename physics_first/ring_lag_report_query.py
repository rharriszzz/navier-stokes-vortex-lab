"""Audit one direction and reading or list all reading ranges on the 0.8 µm grid."""
import argparse
from fractions import Fraction as F
from functools import lru_cache
from typing import NamedTuple

from .ring_anchors import PROBLEMS
from .ring_coupling import HORIZONTAL
from .ring_exact_lag import eligible
from .ring_gaps_query import inventory
from .ring_intervals_query import CHOICES, details, geometry
from .ring_lag_plan_query import show
from .ring_lag_report import (COUNTS, D, DIRECTIONS, contains, offsets,
                              possible, reading, validate, wrap)
from .ring_lag_report_regions import minimum, partition
from .ring_signs_query import length

GUIDE = ('Each cell gives matches / maximum disjoint. Fail means even four counts can match.',
         'Lower keeps lower facing. Two adds upper far. All keeps both on each side.',
         'Least audits all four choices. Only the saved counts are available.')
IMPOSSIBLE = 'impossible calibration'
MISSING = 'no signed circulation link'


def notation(span):
    if span.lo == span.hi:
        return '{'+show(span.lo)+'}'
    return ('[' if span.left else '(')+show(span.lo)+', '+show(span.hi)+(']' if span.right else ')')


class Selection(NamedTuple):
    size: int
    pool: tuple

    @property
    def numbers(self):
        return tuple(sorted({n for n, _ in self.pool}))

    def matches(self, mask):
        return [row for n, row in self.pool if n in mask]


@lru_cache(maxsize=128)
def selection(problem, measurement, horizontal, site, order):
    ids, candidates = inventory(problem, measurement, site)
    if order is not None:
        if str(order) not in ids:
            if measurement == 'combined' and str(order) in inventory(problem, 'position', site)[0]:
                return Selection(0, ())
            raise ValueError('order outside selection')
        candidates = [r for r in candidates if r[2] == str(order)]
    index = {pair: n for n, pair in geometry().items()}
    selected = tuple((index[r[3:]], r) for r in candidates if eligible(r[3:], D, horizontal))
    return Selection(len(ids) if order is None else 1, selected)


def tally(rows):
    """Every surviving alert vertex is distinct. One edge per accurate vertex is optimal."""
    if len({r[:2]+r[3:5] for r in rows}) != len(rows):
        raise ArithmeticError('repeated alert pair')
    accurate = {r[:2]+tuple(sorted(r[5:])) for r in rows}
    return f'{len(rows)}/{len(accurate)}'


def audit(group, masks, choice):
    if masks is None:
        return IMPOSSIBLE, []
    if not group.size:
        return MISSING, []
    rows = {key: group.matches(m) for key, m in zip(COUNTS, masks, strict=True)}
    state = 'match' if rows[choice] else 'separated'
    return ' | '.join([*(tally(r) for r in rows.values()), minimum(masks, group.numbers), state]), rows[choice]


def query(a, b, nu, tau, eta, direction=None, ell=None, choice='two', horizontal='hidden',
          problem='pairs', measurement='position', site=None, order=None, limit=1,
          ranges=False, ids=False):
    """Return a table for a fixed report or a partition by all four sets of orders."""
    if not ranges and (direction is None or ell is None):
        raise ValueError('give both --direction and --reading, or use --ranges')
    if ranges and ell is not None:
        raise ValueError('omit --reading for --ranges')
    validate(a, b, nu, tau, direction if direction is not None else DIRECTIONS[0],
             eta, choice, horizontal)
    if ell is not None:
        ell = reading(ell)
    if type(limit) is not int or limit < 0:
        raise ValueError('expected a nonnegative example limit')
    if order is not None and type(order) is not int:
        raise ValueError('expected an integer order')
    if site is not None:
        if (not isinstance(site, (tuple, list)) or len(site) != 2 or not isinstance(site[0], str)
                or not site[0] or type(site[1]) not in (str, int, F)):
            raise ValueError('expected a map name and an exact width in mm')
        try:
            site = site[0].lower(), F(site[1])
        except (ValueError, ZeroDivisionError) as exc:
            raise ValueError('expected an exact map width in mm') from exc
    group = selection(problem, measurement, horizontal, site, order)
    a, b, nu, tau, eta = map(F, (a, b, nu, tau, eta))
    scope = f'{site[0].title()} {show(site[1])} mm · ' if site else ''
    if order is not None:
        scope += f'order {order} · '
    lines = [f'{problem} · {measurement} · x {horizontal} · {scope}eligible orders {group.size}',
             f'µm · s in [{show(a)}, {show(b)}] · |λ| ≤ {show(nu)} · τ {show(tau)} · η {show(eta)}',
             f'Both starts and four movements · saved {CHOICES[choice]}', *GUIDE,
             f'reading | none | lower | two | all | least | saved {choice}']
    for d in (DIRECTIONS if direction is None else (direction,)):
        lines.append(d)
        for span, masks in partition(a, b, nu, tau, d, eta, group.numbers):
            if not ranges and not contains(span, ell):
                continue
            result, found = audit(group, masks, choice)
            lines.append(f'{notation(span) if ranges else show(ell)} | {result}')
            if ids and group.size and masks is not None:
                lines.append('  saved order IDs ' + (' '.join(r[2] for r in found) or 'none'))
            if ranges or masks is None:
                continue
            allowed = offsets(nu, tau, d, ell, eta)
            lines.append('Possible true offsets in µm  '+' ∪ '.join(map(notation, allowed)))
            for row in found[:limit]:
                item = possible(row[3:], a, b, nu, tau, d, ell, eta, choice, horizontal)
                if not item:
                    raise ArithmeticError('missing record for observed report')
                x, y = item.marks.a.lag, item.marks.b.lag
                lines.append(f'True offsets {show(x)}, {show(y)} µm · circular errors '
                             f'{show(abs(wrap(x-ell)))}, {show(abs(wrap(y-ell)))} µm')
                lines.extend(details(row, D, item.marks, choice, measurement))
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__,
        epilog='Use --exact=-3/10 for a negative fraction. Both raw half steps read −0.4.')
    parser.add_argument('--a', type=length, help='lower shift endpoint in µm')
    parser.add_argument('--b', type=length, help='upper shift endpoint in µm')
    parser.add_argument('--exact', type=length, help='fix the shift s in µm')
    parser.add_argument('--bound', type=length, required=True, help='true |λ| bound ν in µm')
    parser.add_argument('--band', type=length, required=True, help='unresolved half-width τ in µm')
    parser.add_argument('--radius', type=length, required=True, help='closed circular reading error η in µm')
    parser.add_argument('--direction', choices=DIRECTIONS, help='observed category, optional for --ranges')
    view = parser.add_mutually_exclusive_group(required=True)
    view.add_argument('--reading', type=length, help='observed ℓ in [−0.4,0.4) µm')
    view.add_argument('--ranges', action='store_true', help='partition all readings by matching orders')
    parser.add_argument('--counts', choices=COUNTS, default='two', help='saved choice, default two')
    parser.add_argument('--horizontal', choices=HORIZONTAL, default='hidden')
    parser.add_argument('--problem', choices=PROBLEMS, default='pairs')
    parser.add_argument('--measurement', choices=('position', 'combined'), default='position')
    parser.add_argument('--map', nargs=2, metavar=('NAME', 'WIDTH_MM'))
    parser.add_argument('--order', type=int, help='restrict to an R405 order')
    parser.add_argument('--limit', type=int, help='maximum examples for one reading, default one')
    parser.add_argument('--ids', action='store_true', help='list matching order IDs for the saved choice')
    args = parser.parse_args()
    if args.exact is not None:
        if args.a is not None or args.b is not None:
            parser.error('give either --exact or the two endpoints')
        args.a = args.b = args.exact
    if args.ranges and args.limit is not None:
        parser.error('--limit applies to a single reading')
    try:
        lines = query(args.a, args.b, args.bound, args.band, args.radius, args.direction,
                      args.reading, args.counts, args.horizontal, args.problem, args.measurement,
                      args.map, args.order, 1 if args.limit is None else args.limit, args.ranges, args.ids)
    except ValueError as exc:
        parser.error(str(exc))
    print(*lines, sep='\n')


if __name__ == '__main__':
    main()
