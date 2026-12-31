"""Bound the change of the physical zero per transition in an ordered calibration."""
import argparse
from fractions import Fraction as F
from functools import lru_cache
from itertools import pairwise

from .ring_anchors import PROBLEMS
from .ring_coupling import HORIZONTAL
from .ring_intervals_query import CHOICES
from .ring_lag_edges_query import _map, _records
from .ring_lag_mismatch import distance, given
from .ring_lag_plan_query import show, threshold
from .ring_lag_report_query import MISSING, audit, notation, selection
from .ring_lag_sequence import calibrate
from .ring_lag_sequence_audit import analyze, compare
from .ring_lag_sequence_cases import scenarios
from .ring_lag_steps import DIRECTIONS
from .ring_lag_zero import Pair
from .ring_lag_zero_audit import COUNTS, Target, outcome
from .ring_lag_zero_query import GUIDE, TERMS, _assignment, _items, _settings, _spans, _tiles, pair
from .ring_signs_query import length

LABELS = dict(ordered='One sequence and one band', tight='Control · tight edge intervals',
              closed='Control · closed edge intervals')


def _heading(check):
    yield LABELS[check.mode]
    if check.mode != 'ordered':
        yield '  Independent edge intervals can include settings outside the history.'


def _sequence(witness):
    yield from _assignment(witness)
    steps = tuple(b.z-a.z for a, b in pairwise(witness.steps))
    yield '  Signed changes · '+_items(map(show, steps))


def _parts(sets):
    if sets is None:
        return 'impossible'
    return ' · '.join(f'z{i} {_spans(t)}' for i, t in enumerate(sets, 1)) or 'no checks'


def _bands(here, delta):
    yield f'At Δ = {show(delta)} · {here.state}'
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
def _models(history, k, r, edges, target, controls):
    if controls:
        return compare(history, k, r, target, edges=edges)
    return dict(ordered=analyze(calibrate(history, k, r, edges=edges), target))


@lru_cache(maxsize=256)
def _at(check, delta):
    return check.at(delta)


def _setup(pairs, kappa, rho, delta, edges, controls, support):
    given(edges)
    history = tuple(pairs)
    if not all(isinstance(s, Pair) for s in history) or type(controls) is not bool:
        raise ValueError('expected position pairs and a boolean control flag')
    k, r = distance(kappa), distance(rho, 'zero radius')
    if delta is not None and (type(delta) not in (int, F) or not 0 <= delta <= 2*r):
        raise ValueError('expected exact change bound Δ in [0,2ρ] µm')
    if support and delta is None:
        raise ValueError('supply --delta with --support')
    return history, k, r, tuple(edges) if edges is not None else None


def _inputs(history, k, r, edges):
    yield f'ρ = {show(r)} · change per transition Δ in [0, {show(2*r)}]'
    yield from _settings(history, k, edges)


def calibration(pairs, kappa, rho, delta=None, *, edges=None, controls=False, support=False):
    """First feasible history and optional assignments at a particular Δ."""
    history, k, r, edges = _setup(pairs, kappa, rho, delta, edges, controls, support)
    lines = list(_inputs(history, k, r, edges))
    for check in _models(history, k, r, edges, None, controls).values():
        lines.extend(_heading(check))
        lines.append('  History Δ '+threshold(check.thresholds(())['history']))
        if delta is not None:
            here = _at(check, delta)
            lines.extend(_bands(here, delta))
            for p in here.pieces:
                lines.append(f'  Example m {show(p.m)}, p {show(p.p)}')
                if p.witness:
                    lines.extend(_sequence(p.witness))
            if support and check.mode == 'ordered':
                lines.append('  Individual ranges, dependent · '+_parts(check.model.sections(delta)))
    return lines


def _timeline(check, group, choice, ids):
    cuts = check.thresholds(group.numbers)
    yield f'History Δ {threshold(cuts["history"])} · target Δ {threshold(cuts["target"])}'
    yield 'First match · '+(' · '.join(f'{k} {threshold(cuts[k])}' for k in COUNTS)
                            if group.size else MISSING)
    yield f'Δ range | none | lower | two | all | least | saved {choice} | local costs'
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


def _support(check, group, choice, delta):
    j = tuple(COUNTS).index(choice)
    yield f'Individual ranges for saved {choice} at Δ = {show(delta)} · dependent across checks'
    for n in group.numbers:
        tiles = [i for i, t in enumerate(check.tiles, 1) if t.masks is not None and n in t.masks[j]]
        orders = _items(row[2] for row in group.matches((n,)))
        yield f'  Geometry {n} · orders {orders} · '+_parts(check.support(tiles, delta))


def _points(check, group, delta, choice, horizontal, measurement, limit, ids):
    here = _at(check, delta)
    yield from _bands(here, delta)
    if not here.pieces:
        return
    yield f'Tile example | none | lower | two | all | least | saved {choice}'
    for p in here.pieces:
        state, rows = (('impossible target', []) if p.masks is None else audit(group, p.masks, choice))
        yield f'Tile {p.tile} · m {show(p.m)}, p {show(p.p)} | {state}'
        if ids and group.size and p.masks is not None:
            yield '  saved order IDs '+_items(r[2] for r in rows)
        if p.witness:
            yield from _sequence(p.witness)
            if p.masks is not None:
                yield from _records(rows[:limit], *check.target.at(p.m, p.p), choice, horizontal, measurement)


def query(pairs, kappa, rho, target, delta=None, *, edges=None, controls=False, choice='two',
          horizontal='hidden', problem='pairs', measurement='position', site=None,
          order=None, ids=False, limit=1, support=False):
    """List exact thresholds and one possible setting in each reachable target tile."""
    if not isinstance(target, Target) or choice not in COUNTS or horizontal not in HORIZONTAL:
        raise ValueError('expected a target, valid saved counts and horizontal alignment')
    if type(limit) is not int or limit < 0 or order is not None and type(order) is not int:
        raise ValueError('expected a nonnegative example limit and an integer order')
    if problem not in PROBLEMS or measurement not in ('position', 'combined'):
        raise ValueError('unknown problem or measurement')
    history, k, r, edges = _setup(pairs, kappa, rho, delta, edges, controls, support)
    site = _map(site)
    group = selection(problem, measurement, horizontal, site, order)
    scope = f'{site[0].title()} {show(site[1])} mm · ' if site else ''
    if order is not None:
        scope += f'order {order} · '
    lines = [f'{problem} · {measurement} · x {horizontal} · {scope}eligible orders {group.size}',
             *_inputs(history, k, r, edges),
             f'Target · s in [{show(target.a)}, {show(target.b)}] · |λ| ≤ {show(target.nu)}'
             f' · {target.direction} · ℓ {show(target.ell)} · η {show(target.eta)}',
             f'Both starts and four movements · saved {CHOICES[choice]}', *GUIDE]
    for check in _models(history, k, r, edges, target, controls).values():
        lines.extend(_heading(check))
        lines.extend(_timeline(check, group, choice, ids))
        if support and check.mode == 'ordered' and group.numbers:
            lines.extend(_support(check, group, choice, delta))
        if delta is not None:
            lines.extend(_points(check, group, delta, choice, horizontal, measurement, limit, ids))
    return lines


def main():
    catalog = {n: (history, k, r, t) for n, history, k, r, t in scenarios()}
    parser = argparse.ArgumentParser(description=__doc__,
        epilog='Use −0.4 at either half step. Attach a negative fraction with = outside a pair.')
    parser.add_argument('--scenario', help='use a named history, cap, radius and target from --list')
    parser.add_argument('--list', action='store_true', help='print example names')
    parser.add_argument('--pair', action='append', type=pair, default=[],
        metavar='"LO HI D+ L+ E+ D- L- E- R+LO R+HI R-LO R-HI"',
        help='repeat in order, N/U/P directions, omit all four raw limits for unrestricted positions')
    parser.add_argument('--mismatch', type=length, help='fixed κ in µm, overrides a named cap')
    parser.add_argument('--rho', type=length, help='fixed zero radius ρ in µm, overrides a named radius')
    parser.add_argument('--delta', type=length, help='also show settings at this change bound Δ')
    parser.add_argument('--edges', type=length, nargs=2, metavar=('MINUS', 'PLUS'))
    parser.add_argument('--compare', action='store_true', help='include both edge interval controls')
    parser.add_argument('--calibration', action='store_true', help='check only the calibration history')
    parser.add_argument('--support', action='store_true', help='show marginal zero ranges at --delta')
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
    parser.add_argument('--limit', type=int, default=1, help='examples per physical tile at the specified Δ')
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
    history, k, r, t = args.pair, args.mismatch, args.rho, None
    if args.scenario is not None:
        if args.scenario not in catalog or args.pair or specified:
            parser.error('choose a name from --list or supply your own history and target')
        history, cap, radius, t = catalog[args.scenario]
        if r is None:
            r = radius
        if k is None:
            k = cap
    if k is None or r is None:
        parser.error('supply --mismatch and --rho with your own observations')
    try:
        if args.calibration:
            if (specified or args.map or args.order is not None or args.ids or args.counts != 'two'
                    or args.limit != 1 or args.measurement != 'position'
                    or args.problem != 'pairs' or args.horizontal != 'hidden'):
                parser.error('omit target settings and selection with --calibration')
            lines = calibration(history, k, r, args.delta, edges=args.edges,
                                controls=args.compare, support=args.support)
        else:
            if t is None:
                if None in values:
                    parser.error('give a scenario or the shift, --bound, --direction, --reading and --radius')
                t = Target(*values)
            lines = query(history, k, r, t, args.delta, edges=args.edges, controls=args.compare,
                          choice=args.counts, horizontal=args.horizontal, problem=args.problem,
                          measurement=args.measurement, site=args.map, order=args.order,
                          limit=args.limit, ids=args.ids, support=args.support)
    except ValueError as exc:
        parser.error(str(exc))
    print(*lines, sep='\n')


if __name__ == '__main__':
    main()
