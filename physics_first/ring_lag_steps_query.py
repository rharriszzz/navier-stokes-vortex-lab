"""Which saved records can still match after opposite calibration steps? Exact µm."""
import argparse

from .ring_anchors import PROBLEMS
from .ring_coupling import HORIZONTAL
from .ring_intervals_query import CHOICES
from .ring_lag_edges_query import _map, _records
from .ring_lag_plan_query import show
from .ring_lag_report_query import GUIDE, audit, notation, selection
from .ring_lag_report_regions import minimum
from .ring_lag_steps import Answer, DIRECTIONS, Step, bounds, calibrate, readings, realize
from .ring_lag_steps_audit import COUNTS, Target, compare, evaluate
from .ring_signs_query import length

LABELS = dict(paired='Paired steps', separate='Control · separate magnitudes',
              bounds='Control · separate tight edge bounds',
              closed='Control · closing all edge endpoints')
SHORT = dict(zip('NUP', DIRECTIONS, strict=True))


def pair(text: str) -> Step:
    """Read a bracket, then direction, reading and radius on each side."""
    fields = text.split()
    if len(fields) != 8:
        raise argparse.ArgumentTypeError('expected "LO HI D+ L+ E+ D- L- E-"')

    def answer(d, ell, eta):
        return Answer(SHORT.get(d, d), length(ell), length(eta))

    try:
        return Step(length(fields[0]), length(fields[1]), answer(*fields[2:5]), answer(*fields[5:]))
    except ValueError as exc:
        raise argparse.ArgumentTypeError(str(exc)) from exc


def region_text(zone):
    order = '' if zone.order == 'free' else ' and '+zone.order
    return f'm {notation(zone.minus)}, p {notation(zone.plus)}{order}'


def _setup(steps, edges):
    yield 'Edge distances in µm · m negative side, p positive side'
    if edges is not None:
        yield f'Known distances m {show(edges[0])}, p {show(edges[1])}'
    for i, step in enumerate(steps, 1):
        addresses = [' ∪ '.join(map(notation, spans)) or 'empty' for spans in readings(step)]
        f, b = step.forward, step.backward
        yield (f'Pair {i} · [{show(step.lo)}, {show(step.hi)}] · '
               f'+ {f.direction} {show(f.ell)} ± {show(f.eta)} · '
               f'− {b.direction} {show(b.ell)} ± {show(b.eta)}')
        yield (f'  Magnitudes from readings alone  + {addresses[0]}  − {addresses[1]}'
               f'  together {addresses[2]}')


def _history(zones, mode):
    yield LABELS[mode]
    if not zones:
        yield 'impossible history'
    for z in zones:
        yield '  '+region_text(z)


def calibration(steps, *, edges=None, controls=False):
    """Only the fixed bands admitted by the step history."""
    steps = tuple(steps)
    zones = calibrate(steps, edges=edges)
    lines = [*_setup(steps, edges), *_history(zones, 'paired')]
    if controls:
        lines.extend(_history(calibrate(steps, edges=edges, separate=True), 'separate'))
        lines.extend(_history(bounds(zones), 'bounds'))
        lines.extend(_history(bounds(zones, close=True), 'closed'))
    return lines


def query(steps, target: Target, *, edges=None, controls=False, choice='two', horizontal='hidden',
          problem='pairs', measurement='position', site=None, order=None, ids=False, limit=1):
    """Report all conditional decisions and the least choice sufficient throughout."""
    if choice not in COUNTS or horizontal not in HORIZONTAL:
        raise ValueError('unknown saved counts or horizontal alignment')
    if type(limit) is not int or limit < 0:
        raise ValueError('expected a nonnegative example limit')
    if order is not None and type(order) is not int:
        raise ValueError('expected an integer order')
    site = _map(site)
    group = selection(problem, measurement, horizontal, site, order)
    steps = tuple(steps)
    if controls:
        results = compare(steps, target, edges=edges)
    else:
        results = {'paired': evaluate(calibrate(steps, edges=edges), target)}
    scope = f'{site[0].title()} {show(site[1])} mm · ' if site else ''
    if order is not None:
        scope += f'order {order} · '
    lines = [f'{problem} · {measurement} · x {horizontal} · {scope}eligible orders {group.size}',
             *_setup(steps, edges),
             f'Target · s in [{show(target.a)}, {show(target.b)}] · |λ| ≤ {show(target.nu)}'
             f' · {target.direction} · ℓ {show(target.ell)} · η {show(target.eta)}',
             f'Both starts and four movements · saved {CHOICES[choice]}', *GUIDE]

    def emit(label, masks):
        if masks is None:
            lines.append(f'{label} | impossible target')
            return []
        result, found = audit(group, masks, choice)
        lines.append(f'{label} | {result}')
        if ids and group.size:
            lines.append('  saved order IDs '+(' '.join(r[2] for r in found) or 'none'))
        return found

    for mode, result in results.items():
        lines.extend(_history(result.zones, mode))
        if not result.zones:
            continue
        lines.append(f'After target | none | lower | two | all | least | saved {choice}')
        costs, states = set(), set()
        for z, masks in result.pieces:
            found = emit(region_text(z), masks)
            if masks is not None and group.size:
                costs.add(minimum(masks, group.numbers))
                states.add(bool(found))
        if result.joint is None:
            continue
        rows = emit('Union over possible edges', result.union)
        if states:
            verdict = ('match at some feasible bands' if len(states) == 2 else
                       'match at every feasible band' if True in states else
                       'separated at every feasible band')
            ordered = ', '.join(k for k in ('0', '1', '2', '4', 'fail') if k in costs)
            least = minimum(result.union, group.numbers)
            lines.append(f'Saved {choice} · {verdict} · least by band {ordered} · least throughout {least}')
        m, p = result.joint
        if mode in ('bounds', 'closed'):
            lines.append('  These edge bounds can include pairs outside the calibration.')
            continue
        lines.append(f'All four lists together at m {show(m)}, p {show(p)} µm')
        for i, (x, y) in enumerate(realize(steps, m, p, separate=mode == 'separate'), 1):
            text = f'x {show(x)}' if mode == 'paired' else f'x+ {show(x)}, x− {show(y)}'
            lines.append(f'  pair {i} · {text} µm')
        if mode == 'paired':
            lines.append('At this band for the target')
            lines.extend(_records(rows[:limit], *target.at(m, p), choice, horizontal, measurement))
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__,
        epilog='Use −0.4 for either half step. Attach a negative fraction with = outside a pair.')
    parser.add_argument('--pair', action='append', type=pair, default=[],
                        metavar='"LO HI D+ L+ E+ D- L- E-"',
                        help='repeat for each bracket and both answers. N negative, U unresolved, P positive')
    parser.add_argument('--edges', type=length, nargs=2, metavar=('MINUS', 'PLUS'),
                        help='also require these known edge distances')
    parser.add_argument('--compare', action='store_true', help='include the three relaxed controls')
    parser.add_argument('--calibration', action='store_true', help='only check the paired history')
    parser.add_argument('--a', type=length)
    parser.add_argument('--b', type=length)
    parser.add_argument('--exact', type=length, help='fixed s instead of --a and --b')
    parser.add_argument('--bound', type=length, help='independent true offset bound ν')
    parser.add_argument('--direction', choices=DIRECTIONS)
    parser.add_argument('--reading', type=length, help='observed ℓ in [−0.4,0.4)')
    parser.add_argument('--radius', type=length, help='circular error η')
    parser.add_argument('--counts', choices=COUNTS, default='two')
    parser.add_argument('--horizontal', choices=HORIZONTAL, default='hidden')
    parser.add_argument('--problem', choices=PROBLEMS, default='pairs')
    parser.add_argument('--measurement', choices=('position', 'combined'), default='position')
    parser.add_argument('--map', nargs=2, metavar=('NAME', 'WIDTH_MM'))
    parser.add_argument('--order', type=int)
    parser.add_argument('--limit', type=int, default=1, help='number of paired examples to print')
    parser.add_argument('--ids', action='store_true', help='show matching IDs for the saved choice')
    args = parser.parse_args()
    if args.exact is not None:
        if args.a is not None or args.b is not None:
            parser.error('give either --exact or --a and --b')
        args.a = args.b = args.exact
    values = args.a, args.b, args.bound, args.direction, args.reading, args.radius
    try:
        if args.calibration:
            if (any(x is not None for x in values) or args.map or args.order is not None or args.ids
                    or args.counts != 'two' or args.limit != 1 or args.measurement != 'position'
                    or args.problem != 'pairs' or args.horizontal != 'hidden'):
                parser.error('omit target settings and selection with --calibration')
            lines = calibration(args.pair, edges=args.edges, controls=args.compare)
        else:
            if None in values:
                parser.error('specify the shift, --bound, --direction, --reading and --radius')
            lines = query(args.pair, Target(*values), edges=args.edges, controls=args.compare,
                          choice=args.counts, horizontal=args.horizontal, problem=args.problem,
                          measurement=args.measurement, site=args.map, order=args.order,
                          limit=args.limit, ids=args.ids)
    except ValueError as exc:
        parser.error(str(exc))
    print(*lines, sep='\n')


if __name__ == '__main__':
    main()
