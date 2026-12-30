"""Audit one observed record with a shared physical zero and raw endpoint intervals."""
import argparse
from functools import lru_cache

from .ring_anchors import PROBLEMS
from .ring_coupling import HORIZONTAL
from .ring_intervals_query import CHOICES
from .ring_lag_edges_query import _map, _records
from .ring_lag_mismatch import distance, given
from .ring_lag_plan_query import show, threshold
from .ring_lag_report_query import MISSING, audit, notation, selection
from .ring_lag_steps import DIRECTIONS
from .ring_lag_steps_query import pair as step
from .ring_lag_zero import Pair, calibrate
from .ring_lag_zero_audit import COUNTS, Target, analyze, compare, outcome
from .ring_lag_zero_cases import scenarios
from .ring_lag_zero_constraints import M, P
from .ring_signs_query import length

LABELS = dict(shared='One shared zero', separate='Control · one zero per pair',
              tight='Control · tight edge intervals', closed='Control · closed edge intervals')
GUIDE = ('Each cell gives union orders / union disjoint / most disjoint at one setting.',
         'Least covers all feasible settings. Fail means even four counts can match.',
         'Lower saves lower facing. Two adds upper far. All saves both on each side.')
TERMS = {(M, 0): 'm', (P, 0): 'p', (M, P): 'm+p', (M, -P): 'm−p'}


def pair(text):
    fields = text.split()
    if len(fields) not in (8, 12):
        raise argparse.ArgumentTypeError('expected one step followed by four raw interval endpoints')
    s = step(' '.join(fields[:8]))
    if len(fields) == 8:
        return Pair(s)
    try:
        return Pair(s, tuple(map(length, fields[8:10])), tuple(map(length, fields[10:])))
    except ValueError as exc:
        raise argparse.ArgumentTypeError(str(exc)) from exc


def _interval(t):
    return f'[{show(t[0])}, {show(t[1])}]'


def _spans(parts):
    return ' ∪ '.join(map(notation, parts)) or 'empty'


def _items(values):
    return ' '.join(map(str, values)) or 'none'


def _tiles(values):
    return ' '.join(str(v) if v else '–' for v in values)


def _settings(history, k, edges):
    yield f'κ = {show(k)} · |x+ − x−| ≤ κ, |z| ≤ ρ · all distances in µm'
    if edges is not None:
        yield f'Known distances m {show(edges[0])}, p {show(edges[1])}'
    for i, obs in enumerate(history, 1):
        s = obs.step
        x, y = s.forward, s.backward
        yield (f'Pair {i} · {_interval((s.lo, s.hi))} · '
               f'+ {x.direction} {show(x.ell)} ± {show(x.eta)} · '
               f'− {y.direction} {show(y.ell)} ± {show(y.eta)}')
        yield f'  r+ {_interval(obs.plus)}, r− {_interval(obs.minus)}'


def _history(check):
    yield LABELS[check.mode]
    if check.mode == 'shared':
        yield '  History z before applying ρ · '+_spans(check.model.ranges())
    if check.mode in ('tight', 'closed'):
        yield '  Independent edge intervals can include settings outside the history.'


def _assignment(witness):
    if not witness.steps and witness.zero is not None:
        yield '  z '+show(witness.zero)
    for i, (z, x, y, a, b) in enumerate(witness.steps, 1):
        yield (f'  pair {i} · z {show(z)} · r+ {show(a)}, r− {show(b)}'
               f' · x+ {show(x)}, x− {show(y)} · difference {show(abs(x-y))}')


def _bands(here):
    yield f'At ρ = {show(here.rho)} · {here.state}'
    for i, rows in enumerate(here.bands, 1):
        bounds = {(a, b): (c, strict) for a, b, c, strict in rows}
        tests = []
        for (a, b), term in TERMS.items():
            if (-a, -b) in bounds:
                c, strict = bounds[-a, -b]
                tests.append(term+(' > ' if strict else ' ≥ ')+show(-c))
            if (a, b) in bounds:
                c, strict = bounds[a, b]
                tests.append(term+(' < ' if strict else ' ≤ ')+show(c))
        yield f'  Region {i} · '+', '.join(tests)


@lru_cache(maxsize=256)
def _models(history, k, edges, target, controls):
    if controls:
        return compare(history, k, target, edges=edges)
    return dict(shared=analyze(calibrate(history, k, edges=edges), target))


@lru_cache(maxsize=256)
def _at(check, rho):
    return check.at(rho)


def _setup(pairs, kappa, edges, rho, controls):
    given(edges)
    history = tuple(pairs)
    if not all(isinstance(s, Pair) for s in history) or type(controls) is not bool:
        raise ValueError('expected position pairs and a boolean control flag')
    return (history, distance(kappa), tuple(edges) if edges is not None else None,
            distance(rho, 'zero radius') if rho is not None else None)


def calibration(pairs, kappa, rho=None, *, edges=None, controls=False):
    """Check just the calibration history."""
    history, k, edges, rho = _setup(pairs, kappa, edges, rho, controls)
    lines = list(_settings(history, k, edges))
    for check in _models(history, k, edges, None, controls).values():
        lines.extend(_history(check))
        lines.append('  History ρ '+threshold(check.thresholds(())['history']))
        if rho is not None:
            here = _at(check, rho)
            lines.extend(_bands(here))
            for p in here.pieces:
                lines.append(f'  Example m {show(p.m)}, p {show(p.p)}')
                if p.witness:
                    lines.extend(_assignment(p.witness))
    return lines


def _timeline(check, group, choice, ids):
    cuts = check.thresholds(group.numbers)
    yield f'History ρ {threshold(cuts["history"])} · target ρ {threshold(cuts["target"])}'
    yield 'First match · '+(' · '.join(f'{k} {threshold(cuts[k])}' for k in COUNTS)
                            if group.size else MISSING)
    yield f'ρ range | none | lower | two | all | least | saved {choice} | local costs'
    j = tuple(COUNTS).index(choice)
    for stage in check.stages:
        title = notation(stage.span)
        result = outcome(group, check.tiles, stage)
        if result is None:
            state = ('impossible history' if not stage.tiles else
                     'impossible target' if stage.union is None else MISSING)
            yield f'{title} | {state}'
            continue
        cells = [f'{len(q)}/{n}/{a}' for q, n, a in
                 zip(result.lists, result.disjoint, result.maximum, strict=True)]
        match = [not set(group.numbers).isdisjoint(t[j]) for i in stage.tiles
                 if (t := check.tiles[i-1].masks) is not None]
        verdict = 'match throughout' if all(match) else 'match at some settings' if any(match) else 'separated'
        yield ' | '.join([title, *cells, result.least, verdict, ','.join(result.costs)])
        yield (f'  All lists together · tile {result.joint or "none"}'
               f' · all maxima together · tile {result.together or "none"}')
        yield f'  Full list tiles {_tiles(result.full)} · maximum tiles {_tiles(result.best)}'
        if ids:
            yield '  union order IDs '+_items(result.lists[j])


def _support(check, group, choice):
    j = tuple(COUNTS).index(choice)
    yield 'Shared z for the saved choice before applying ρ'
    for n in group.numbers:
        tiles = [i for i, t in enumerate(check.tiles, 1) if t.masks is not None and n in t.masks[j]]
        orders = _items(row[2] for row in group.matches((n,)))
        yield f'  Geometry {n} · {_spans(check.support(tiles))} · orders {orders}'


def _points(check, group, rho, choice, horizontal, measurement, limit, ids):
    here = _at(check, rho)
    yield from _bands(here)
    if not here.pieces:
        return
    yield f'Tile example | none | lower | two | all | least | saved {choice}'
    for p in here.pieces:
        state, rows = (('impossible target', []) if p.masks is None else audit(group, p.masks, choice))
        yield f'Tile {p.tile} · m {show(p.m)}, p {show(p.p)} | {state}'
        if ids and group.size and p.masks is not None:
            yield '  saved order IDs '+_items(r[2] for r in rows)
        if p.witness:
            yield from _assignment(p.witness)
            if p.masks is not None:
                yield from _records(rows[:limit], *check.target.at(p.m, p.p), choice, horizontal, measurement)


def query(pairs, kappa, target, rho=None, *, edges=None, controls=False, choice='two',
          horizontal='hidden', problem='pairs', measurement='position', site=None,
          order=None, ids=False, limit=1, support=False):
    """List exact thresholds and one possible setting in each reachable target tile."""
    if not isinstance(target, Target) or choice not in COUNTS or horizontal not in HORIZONTAL:
        raise ValueError('expected a target, valid saved counts and horizontal alignment')
    if type(limit) is not int or limit < 0 or order is not None and type(order) is not int:
        raise ValueError('expected a nonnegative example limit and an integer order')
    if problem not in PROBLEMS or measurement not in ('position', 'combined'):
        raise ValueError('unknown problem or measurement')
    history, k, edges, rho = _setup(pairs, kappa, edges, rho, controls)
    site = _map(site)
    group = selection(problem, measurement, horizontal, site, order)
    scope = f'{site[0].title()} {show(site[1])} mm · ' if site else ''
    if order is not None:
        scope += f'order {order} · '
    lines = [f'{problem} · {measurement} · x {horizontal} · {scope}eligible orders {group.size}',
             *_settings(history, k, edges),
             f'Target · s in [{show(target.a)}, {show(target.b)}] · |λ| ≤ {show(target.nu)}'
             f' · {target.direction} · ℓ {show(target.ell)} · η {show(target.eta)}',
             f'Both starts and four movements · saved {CHOICES[choice]}', *GUIDE]
    for check in _models(history, k, edges, target, controls).values():
        lines.extend(_history(check))
        lines.extend(_timeline(check, group, choice, ids))
        if support and check.mode == 'shared' and group.numbers:
            lines.extend(_support(check, group, choice))
        if rho is not None:
            lines.extend(_points(check, group, rho, choice, horizontal, measurement, limit, ids))
    return lines


def main():
    catalog = {n: (history, k, t) for n, history, k, t in scenarios()}
    parser = argparse.ArgumentParser(description=__doc__,
        epilog='Use −0.4 at either half step. Attach a negative fraction with = outside a pair.')
    parser.add_argument('--scenario', help='use a named history, mismatch cap and target from --list')
    parser.add_argument('--list', action='store_true', help='print example names')
    parser.add_argument('--pair', action='append', type=pair, default=[],
        metavar='"LO HI D+ L+ E+ D- L- E- R+LO R+HI R-LO R-HI"',
        help='repeat for each pair, N/U/P directions, omit all four raw limits for unrestricted positions')
    parser.add_argument('--mismatch', type=length, help='fixed κ in µm, overrides a named cap')
    parser.add_argument('--rho', type=length, help='also give assignments at this zero radius')
    parser.add_argument('--edges', type=length, nargs=2, metavar=('MINUS', 'PLUS'))
    parser.add_argument('--compare', action='store_true', help='include separate zeros and edge intervals')
    parser.add_argument('--calibration', action='store_true', help='check only the calibration history')
    parser.add_argument('--support', action='store_true', help='show common zeros for each surviving order')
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
    parser.add_argument('--limit', type=int, default=1, help='examples per physical tile at the specified ρ')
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
    history, k, t = args.pair, args.mismatch, None
    if args.scenario is not None:
        if args.scenario not in catalog or args.pair or specified:
            parser.error('choose a name from --list or supply your own history and target')
        history, cap, t = catalog[args.scenario]
        if k is None:
            k = cap
    if k is None:
        parser.error('supply --mismatch with your own observations')
    try:
        if args.calibration:
            if (specified or args.map or args.order is not None or args.ids or args.counts != 'two'
                    or args.limit != 1 or args.measurement != 'position' or args.support
                    or args.problem != 'pairs' or args.horizontal != 'hidden'):
                parser.error('omit target settings and selection with --calibration')
            lines = calibration(history, k, args.rho, edges=args.edges, controls=args.compare)
        else:
            if t is None:
                if None in values:
                    parser.error('give a scenario or the shift, --bound, --direction, --reading and --radius')
                t = Target(*values)
            lines = query(history, k, t, args.rho, edges=args.edges, controls=args.compare,
                          choice=args.counts, horizontal=args.horizontal, problem=args.problem,
                          measurement=args.measurement, site=args.map, order=args.order,
                          limit=args.limit, ids=args.ids, support=args.support)
    except ValueError as exc:
        parser.error(str(exc))
    print(*lines, sep='\n')


if __name__ == '__main__':
    main()
