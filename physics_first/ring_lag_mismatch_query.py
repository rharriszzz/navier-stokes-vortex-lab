"""Find the first mismatch bound admitting a history, report or matching record."""
import argparse
from functools import lru_cache

from .ring_anchors import PROBLEMS
from .ring_coupling import HORIZONTAL
from .ring_intervals_query import CHOICES
from .ring_lag_edges_query import _map, _records
from .ring_lag_mismatch import Interval, bounds, calibrate, distance, given, history, realize
from .ring_lag_mismatch_audit import COUNTS, Target, compare, evaluate, first, sweep, thresholds
from .ring_lag_mismatch_cases import scenarios
from .ring_lag_plan_query import show, threshold
from .ring_lag_report_query import GUIDE, MISSING, audit, notation, selection
from .ring_lag_report_regions import minimum
from .ring_lag_steps import DIRECTIONS
from .ring_lag_steps_query import pair
from .ring_signs_query import length

LABELS = {'actual': 'Calibrated bands', 'bounds': 'Control · tight edge ranges',
          'closed': 'Control · closing the ranges'}
TITLE = 'κ bounds |x+ − x−| in every pair · all distances in µm'


def region_text(z):
    extra = (' and m−p < κ' if z.mp else '') + (' and p−m < κ' if z.pm else '')
    return f'm {notation(z.minus)}, p {notation(z.plus)}{extra}'


def _settings(steps, edges):
    yield TITLE
    if edges is not None:
        yield f'Known distances m {show(edges[0])}, p {show(edges[1])}'
    for i, s in enumerate(steps, 1):
        x, y = s.forward, s.backward
        yield (f'Pair {i} · [{show(s.lo)}, {show(s.hi)}] · '
               f'+ {x.direction} {show(x.ell)} ± {show(x.eta)} · '
               f'− {y.direction} {show(y.ell)} ± {show(y.eta)}')


def _assignment(steps, point, k, label):
    m, p = point
    yield f'{label} at m {show(m)}, p {show(p)}'
    for i, (x, y) in enumerate(realize(steps, m, p, k), 1):
        yield f'  pair {i} · x+ {show(x)}, x− {show(y)} · difference {show(abs(x-y))}'


def _zones(mode, zones):
    yield LABELS[mode]
    if not zones:
        yield 'impossible history'
    for z in zones:
        yield '  '+region_text(z)


def _setup(steps, edges, kappa, controls):
    if controls and kappa is None:
        raise ValueError('give --mismatch for the edge range controls')
    given(edges)
    return (history(steps), tuple(edges) if edges is not None else None,
            distance(kappa) if kappa is not None else None)


@lru_cache(maxsize=256)
def _ranges(steps, target, edges):
    return sweep(steps, target, edges=edges)


def calibration(steps, kappa=None, *, edges=None, controls=False):
    """Check just the opposite steps, with no observed target."""
    steps, edges, k = _setup(steps, edges, kappa, controls)
    slices = _ranges(steps, None, edges)
    start = first(slices, lambda t: t.tiles)
    lines = [*_settings(steps, edges), 'History '+threshold(start)]
    if k is not None:
        zones = calibrate(steps, k, edges=edges)
        lines.extend((f'At κ = {show(k)}', *_zones('actual', zones)))
        if zones:
            lines.extend(_assignment(steps, zones[0].point(), k, 'One history'))
            if controls:
                lines.extend(_zones('bounds', bounds(zones)))
                lines.extend(_zones('closed', bounds(zones, close=True)))
    return lines


def _summary(group, masks, choices, choice):
    if masks is None:
        return 'impossible target', []
    result, rows = audit(group, masks, choice)
    if not group.size:
        return result, []
    costs = {minimum(m, group.numbers) for m in choices if m is not None}
    least = minimum(masks, group.numbers)
    if not costs or max(costs) != least:
        raise ArithmeticError('no actual band requires this many counts')
    by_band = ','.join(sorted(costs))
    selected = str(len(COUNTS[choice]))
    verdict = ('match at some bands' if rows and min(costs) <= selected else
               'match at every band' if rows else 'separated')
    return result.rsplit(' | ', 1)[0]+f' | {verdict} | {by_band}', rows


def _timeline(target, slices, group, choice):
    """Merge adjacent ranges only when all selected lists and local costs agree."""
    tiles = target.tiles()
    pool = set(group.numbers)
    runs = []
    for row in slices:
        if not row.tiles:
            result, rows = 'impossible history', []
        else:
            result, rows = _summary(group, row.union, (tiles[i-1].masks for i in row.tiles), choice)
        lists = tuple(tuple(n for n in q if n in pool) for q in row.union or ())
        s = row.span
        if runs and (result, lists) == runs[-1][1:3]:
            old = runs.pop()[0]
            s = Interval(old.lo, s.hi, old.left, s.right)
        runs.append((s, result, lists, rows))
    return runs


def query(steps, target: Target, kappa=None, *, edges=None, controls=False, choice='two',
          horizontal='hidden', problem='pairs', measurement='position', site=None,
          order=None, ids=False, limit=1):
    """Thresholds for a selected record, with exact edge conditions at a given κ."""
    if not isinstance(target, Target) or choice not in COUNTS or horizontal not in HORIZONTAL:
        raise ValueError('expected a target, valid saved counts and horizontal alignment')
    if type(limit) is not int or limit < 0 or order is not None and type(order) is not int:
        raise ValueError('expected a nonnegative example limit and an integer order')
    steps, edges, k = _setup(steps, edges, kappa, controls)
    site = _map(site)
    group = selection(problem, measurement, horizontal, site, order)
    slices = _ranges(steps, target, edges)
    cuts = thresholds(slices, group.numbers)
    scope = f'{site[0].title()} {show(site[1])} mm · ' if site else ''
    if order is not None:
        scope += f'order {order} · '
    lines = [f'{problem} · {measurement} · x {horizontal} · {scope}eligible orders {group.size}',
             *_settings(steps, edges),
             f'Target · s in [{show(target.a)}, {show(target.b)}] · |λ| ≤ {show(target.nu)}'
             f' · {target.direction} · ℓ {show(target.ell)} · η {show(target.eta)}',
             f'Both starts and four movements · saved {CHOICES[choice]}',
             f'History {threshold(cuts["history"])} · target {threshold(cuts["target"])}',
             'First match · '+(' · '.join(f'{key} {threshold(cuts[key])}' for key in COUNTS)
                               if group.size else MISSING), *GUIDE]
    header = f'none | lower | two | all | least throughout | saved {choice} | costs by band'
    lines.append('κ range | '+header)

    def emit(label, result, rows):
        lines.append(f'{label} | {result}')
        if ids and group.size and not result.startswith('impossible'):
            lines.append('  saved order IDs '+(' '.join(r[2] for r in rows) or 'none'))

    for s, result, _, rows in _timeline(target, slices, group, choice):
        emit(notation(s), result, rows)
    if k is None:
        return lines
    lines.append(f'At κ = {show(k)}')
    if controls:
        results = compare(steps, target, k, edges=edges)
    else:
        results = {'actual': evaluate(calibrate(steps, k, edges=edges), target)}
    for mode, check in results.items():
        lines.extend(_zones(mode, check.zones))
        if not check.zones:
            break
        lines.append('After target | none | lower | two | all | least | saved '+choice)
        for piece in check.pieces:
            decision = ('impossible target', []) if piece.masks is None else audit(group, piece.masks, choice)
            emit(region_text(piece.zone), *decision)
        if check.joint is None:
            if mode == 'actual':
                lines.extend(_assignment(steps, check.zones[0].point(), k, 'History alone'))
            continue
        summary, rows = _summary(group, check.union, (t.masks for t in check.pieces), choice)
        lines.append('Across feasible bands | '+header)
        emit('Union', summary, rows)
        if mode != 'actual':
            lines.append('  These ranges can include bands outside the history.')
            continue
        lines.extend(_assignment(steps, check.joint, k, 'All four lists together'))
        lines.extend(_records(rows[:limit], *target.at(*check.joint), choice, horizontal, measurement))
    return lines


def main():
    catalog = {name: (steps, t) for name, steps, t in scenarios()}
    parser = argparse.ArgumentParser(description=__doc__,
        epilog='Use −0.4 for either half step. Attach a negative fraction with = outside a pair.')
    parser.add_argument('--scenario', help='use a named history and target from --list')
    parser.add_argument('--list', action='store_true', help='print example names')
    parser.add_argument('--pair', action='append', type=pair, default=[],
                        metavar='"LO HI D+ L+ E+ D- L- E-"', help='repeat for each pair, N/U/P directions')
    parser.add_argument('--mismatch', type=length, help='also show bands and witnesses at this κ')
    parser.add_argument('--edges', type=length, nargs=2, metavar=('MINUS', 'PLUS'))
    parser.add_argument('--compare', action='store_true', help='check tight and closed edge ranges')
    parser.add_argument('--calibration', action='store_true', help='check only the step history')
    parser.add_argument('--a', type=length)
    parser.add_argument('--b', type=length)
    parser.add_argument('--exact', type=length, help='fixed s instead of --a and --b')
    parser.add_argument('--bound', type=length, help='independent true offset bound ν')
    parser.add_argument('--direction', choices=DIRECTIONS)
    parser.add_argument('--reading', type=length)
    parser.add_argument('--radius', type=length, help='circular error η')
    parser.add_argument('--counts', choices=COUNTS, default='two')
    parser.add_argument('--horizontal', choices=HORIZONTAL, default='hidden')
    parser.add_argument('--problem', choices=PROBLEMS, default='pairs')
    parser.add_argument('--measurement', choices=('position', 'combined'), default='position')
    parser.add_argument('--map', nargs=2, metavar=('NAME', 'WIDTH_MM'))
    parser.add_argument('--order', type=int)
    parser.add_argument('--limit', type=int, default=1, help='limit examples at the specified κ')
    parser.add_argument('--ids', action='store_true', help='include matching IDs for the saved choice')
    args = parser.parse_args()
    if args.list:
        print(*catalog, sep='\n')
        return
    if args.exact is not None:
        if args.a is not None or args.b is not None:
            parser.error('give either --exact or --a and --b')
        args.a = args.b = args.exact
    values = args.a, args.b, args.bound, args.direction, args.reading, args.radius
    specified = any(x is not None for x in values)
    steps, target = args.pair, None
    if args.scenario is not None:
        if args.scenario not in catalog or args.pair or specified:
            parser.error('choose one name from --list or supply your own history and target')
        steps, target = catalog[args.scenario]
    try:
        if args.calibration:
            if (specified or args.map or args.order is not None or args.ids or args.counts != 'two'
                    or args.limit != 1 or args.measurement != 'position'
                    or args.problem != 'pairs' or args.horizontal != 'hidden'):
                parser.error('omit target settings and selection with --calibration')
            lines = calibration(steps, args.mismatch, edges=args.edges, controls=args.compare)
        else:
            if target is None:
                if None in values:
                    parser.error('give a scenario or the shift, --bound, --direction, --reading and --radius')
                target = Target(*values)
            lines = query(steps, target, args.mismatch, edges=args.edges, controls=args.compare,
                          choice=args.counts, horizontal=args.horizontal, problem=args.problem,
                          measurement=args.measurement, site=args.map, order=args.order,
                          limit=args.limit, ids=args.ids)
    except ValueError as exc:
        parser.error(str(exc))
    print(*lines, sep='\n')


if __name__ == '__main__':
    main()
