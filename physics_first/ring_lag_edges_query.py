"""Audit one report, scan the readings or find the edge distances that permit a match."""
import argparse
from fractions import Fraction as F

from .ring_anchors import PROBLEMS
from .ring_coupling import HORIZONTAL
from .ring_intervals_query import CHOICES, details
from .ring_lag_edges import COUNTS, D, DIRECTIONS, offsets, possible, reading, validate, wrap
from .ring_lag_edges_inverse import edge_partition
from .ring_lag_edges_regions import decisions, partition, union
from .ring_lag_plan_query import show
from .ring_lag_report_query import GUIDE, audit, notation, selection
from .ring_signs_query import length


def _map(site):
    if site is None:
        return None
    if (not isinstance(site, (tuple, list)) or len(site) != 2 or not isinstance(site[0], str)
            or not site[0] or type(site[1]) not in (str, int, F)):
        raise ValueError('expected a map name and an exact width in mm')
    try:
        return site[0].lower(), F(site[1])
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError('expected an exact map width in mm') from exc


def _records(rows, a, b, nu, minus, plus, d, ell, eta, choice, horizontal, measurement):
    allowed = offsets(nu, minus, plus, d, ell, eta)
    yield 'Possible true offsets in µm  '+' ∪ '.join(map(notation, allowed))
    for row in rows:
        item = possible(row[3:], a, b, nu, minus, plus, d, ell, eta, choice, horizontal)
        if not item:
            raise ArithmeticError('missing record for observed report')
        x, y = item.marks.a.lag, item.marks.b.lag
        yield (f'True offsets {show(x)}, {show(y)} µm · circular errors '
               f'{show(abs(wrap(x-ell)))}, {show(abs(wrap(y-ell)))} µm')
        yield from details(row, D, item.marks, choice, measurement)


def _maximum(a, b, nu, minus, plus, eta, group, choice, target):
    """Find an actual report giving the disjoint maximum for this selection."""
    def score(rows):
        return len({r[:2]+tuple(sorted(r[5:])) for r in rows})

    options = []
    for d in DIRECTIONS:
        for span, masks in partition(a, b, nu, minus, plus, d, eta, group.numbers):
            if masks is not None:
                rows = group.matches(masks[tuple(COUNTS).index(choice)])
                options.append((score(rows), len(rows), d, (span.lo+span.hi)/2))
    disjoint, count, direction, ell = max(options)
    if disjoint != score(target):
        raise ArithmeticError('no report attains the disjoint maximum')
    yield f'Largest single-report total for saved {choice}  {max(n for _, n, _, _ in options)}'
    yield (f'One report attaining the disjoint maximum  {direction} at {show(ell)} µm'
           f' · {count} matches / {disjoint} disjoint')


def query(a, b, nu, eta, *, edges=None, direction=None, ell=None, view='report', choice='two',
          horizontal='hidden', problem='pairs', measurement='position', site=None, order=None,
          ids=False, limit=None):
    """Return lines for one saved record, an edge or reading partition, or the advance union."""
    if view not in ('report', 'edges', 'ranges', 'advance'):
        raise ValueError('unknown view')
    if view in ('report', 'edges'):
        if direction is None or ell is None:
            raise ValueError('give both --direction and --reading')
        ell = reading(ell)
    elif ell is not None or view == 'advance' and direction is not None:
        raise ValueError('omit observations for --advance and omit --reading for --ranges')
    if view == 'edges':
        if edges is not None:
            raise ValueError('omit fixed edges when scanning edge pairs')
        minus = plus = 0
    else:
        if not isinstance(edges, (list, tuple)) or len(edges) != 2:
            raise ValueError('give --edges MINUS PLUS as two nonnegative distances in µm')
        minus, plus = edges
    validate(a, b, nu, minus, plus, direction if direction is not None else 'unresolved',
             eta, choice, horizontal)
    if limit is not None and (view != 'report' or type(limit) is not int or limit < 0):
        raise ValueError('use a nonnegative --limit only for a single report')
    if order is not None and type(order) is not int:
        raise ValueError('expected an integer order')
    site = _map(site)
    group = selection(problem, measurement, horizontal, site, order)
    scope = f'{site[0].title()} {show(site[1])} mm · ' if site else ''
    if order is not None:
        scope += f'order {order} · '
    band = (f'ℓ {show(ell)}' if view == 'edges' else
            f'τ₋ {show(minus)} · τ₊ {show(plus)}')
    axis = {'edges': 'τ₋ | τ₊', 'advance': 'reports'}.get(view, 'reading')
    lines = [f'{problem} · {measurement} · x {horizontal} · {scope}eligible orders {group.size}',
             f'µm · s in [{show(a)}, {show(b)}] · |λ| ≤ {show(nu)} · {band} · η {show(eta)}',
             f'Both starts and four movements · saved {CHOICES[choice]}', *GUIDE,
             f'{axis} | none | lower | two | all | least | saved {choice}']

    def emit(label, masks):
        result, found = audit(group, masks, choice)
        lines.append(f'{label} | {result}')
        if ids and group.size and masks is not None:
            lines.append('  saved order IDs ' + (' '.join(r[2] for r in found) or 'none'))
        return found

    if view == 'advance':
        lines.append('All directions and readings · each order may use a different report')
        target = emit('union', union(a, b, nu, minus, plus, eta))
        if group.size:
            lines.extend(_maximum(a, b, nu, minus, plus, eta, group, choice, target))
        return lines
    for d in (DIRECTIONS if direction is None else (direction,)):
        lines.append(d)
        if view == 'edges':
            for box, masks in edge_partition(a, b, nu, d, ell, eta, group.numbers):
                emit(f'{notation(box.minus)} | {notation(box.plus)}', masks)
        elif view == 'ranges':
            for span, masks in partition(a, b, nu, minus, plus, d, eta, group.numbers):
                emit(notation(span), masks)
        else:
            masks = decisions(a, b, nu, minus, plus, d, ell, eta)
            found = emit(show(ell), masks)
            if masks is not None:
                lines.extend(_records(found[:1 if limit is None else limit], a, b, nu, minus,
                                      plus, d, ell, eta, choice, horizontal, measurement))
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__,
        epilog='Attach a negative fraction with =. Use −0.4 for either half step. Lengths in µm.')
    parser.add_argument('--a', type=length, help='lower shift endpoint')
    parser.add_argument('--b', type=length, help='upper shift endpoint')
    parser.add_argument('--exact', type=length, help='fix s instead of specifying endpoints')
    parser.add_argument('--bound', type=length, required=True, help='true offset bound ν')
    parser.add_argument('--radius', type=length, required=True, help='closed circular reading error η')
    band = parser.add_mutually_exclusive_group(required=True)
    band.add_argument('--edges', type=length, nargs=2, metavar=('MINUS', 'PLUS'),
                      help='distances from zero to the negative and positive band edges')
    band.add_argument('--edge-ranges', action='store_true',
                      help='list all edge pairs for this direction and reading')
    parser.add_argument('--direction', choices=DIRECTIONS, help='observed category, optional for --ranges')
    view = parser.add_mutually_exclusive_group(required=True)
    view.add_argument('--reading', type=length, help='observed ℓ in [−0.4,0.4)')
    view.add_argument('--ranges', action='store_true', help='list reading intervals for fixed edges')
    view.add_argument('--advance', action='store_true', help='take the union over all reports')
    parser.add_argument('--counts', choices=COUNTS, default='two', help='saved choice, default two')
    parser.add_argument('--horizontal', choices=HORIZONTAL, default='hidden')
    parser.add_argument('--problem', choices=PROBLEMS, default='pairs')
    parser.add_argument('--measurement', choices=('position', 'combined'), default='position')
    parser.add_argument('--map', nargs=2, metavar=('NAME', 'WIDTH_MM'))
    parser.add_argument('--order', type=int, help='restrict to one R405 order')
    parser.add_argument('--limit', type=int, help='maximum examples for one report, default one')
    parser.add_argument('--ids', action='store_true', help='list order IDs matching the saved fields')
    args = parser.parse_args()
    if args.exact is not None:
        if args.a is not None or args.b is not None:
            parser.error('give either --exact or the two endpoints')
        args.a = args.b = args.exact
    if args.edge_ranges:
        mode = 'edges'
    elif args.ranges:
        mode = 'ranges'
    elif args.advance:
        mode = 'advance'
    else:
        mode = 'report'
    try:
        lines = query(args.a, args.b, args.bound, args.radius, edges=args.edges,
                      direction=args.direction, ell=args.reading, view=mode, choice=args.counts,
                      horizontal=args.horizontal, problem=args.problem, measurement=args.measurement,
                      site=args.map, order=args.order, ids=args.ids, limit=args.limit)
    except ValueError as exc:
        parser.error(str(exc))
    print(*lines, sep='\n')


if __name__ == '__main__':
    main()
