"""Audit independent zero readings and the consequences of keeping only a change limit."""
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
from .ring_lag_readings import Pair, calibrate
from .ring_lag_readings_audit import analyze, compare
from .ring_lag_readings_bounds import peak, profile
from .ring_lag_readings_cases import scenarios
from .ring_lag_report_query import audit, notation, selection
from .ring_lag_sequence_query import _at, _bands, _parts, _sequence, _support, _timeline
from .ring_lag_steps import DIRECTIONS
from .ring_lag_zero_audit import COUNTS, Target
from .ring_lag_zero_query import GUIDE, _items, _settings, _spans, pair
from .ring_signs_query import length

LABELS = dict(readings='Keep the individual readings',
              sharp='Discard readings · sharp change limit with its contact flag',
              closed='Discard readings · include equality at the sharp limit',
              intervals='Discard readings · closed limit from independent intervals')
NEAR = F(1, 10**6)


def zeros(text):
    """Question marks are unobserved positions on the linear scale."""
    if not text.split():
        raise argparse.ArgumentTypeError('expected readings in order, using ? for missing')
    return tuple(None if v == '?' else length(v) for v in text.split())


def _epsilon(lines):
    """R435 table labels use Δ. Here the parameter of every table is ε."""
    for line in lines:
        yield line.replace('Δ', 'ε')


def _inputs(model, edges):
    yield f'ρ = {show(model.rho)} · zero reading error ε in [0, {show(model.maximum)}]'
    values = _items('?' if c is None else show(c) for c in model.readings)
    yield f'Readings in order · {values} · ? means unobserved'
    yield from _settings(model.pairs, model.kappa, edges)


def _formula(line):
    if not line.rate:
        return show(line.base)
    term = 'ε' if line.rate == 1 else f'{line.rate}ε'
    if not line.base:
        return term
    return term+(' + ' if line.base > 0 else ' − ')+show(abs(line.base))


def _profiles(model):
    yield 'D is the largest absolute change between consecutive checks.'
    for name, limits in (('All fits', model.limits), ('Reading intervals alone', model.independent)):
        yield f'{name} · ε range | bound | limiting signed change'
        spans = profile(limits, model.maximum)
        if not spans:
            yield '  impossible history'
        for s, line, i, sign in spans:
            label = 'none' if not i else (f'z{i+1}−z{i}' if sign > 0 else f'z{i}−z{i+1}')
            yield f'  {notation(s)} | D {"<" if line.strict else "≤"} {_formula(line)} | {label}'


def _witness(model, e, witness):
    distance = max((abs(t.z-s.z) for s, t in pairwise(witness.steps)), default=F(0))
    missed = [i for i, (s, c) in enumerate(zip(witness.steps, model.readings, strict=True), 1)
              if c is not None and abs(s.z-c) > e]
    yield f'  D {show(distance)} · missed readings {_items(missed)}'
    yield from _sequence(witness)


@lru_cache(maxsize=512)
def _curves(model):
    return tuple(_profiles(model))


@lru_cache(maxsize=512)
def _examples(model, e):
    lower, upper = model.lower(e), model.upper(e)
    independent = peak(model.independent, e)
    lines = [f'At ε = {show(e)} · intervals alone give D ≤ {show(independent.value)}']
    if upper is None:
        return (*lines, '  impossible history')
    lines.append(f'  A fit exists for change caps {threshold(lower)} · every fit has D '
                 f'{"≤" if upper.attained else "<"} {show(upper.value)}')
    d = lower.radius if lower.attained else min(lower.radius+NEAR/2, model.maximum)
    for label, included, fit in (('Small', lower.attained, model.fit(e, d)),
                                 ('Large', upper.attained, model.extreme(e, tolerance=NEAR))):
        contact = 'attained' if included else f'within {show(NEAR)} µm of excluded limit'
        lines.append(f'  {label} change · {contact} · m {show(fit.m)}, p {show(fit.p)}')
        lines.extend(_witness(model, e, fit))
    for i, spans in enumerate(model.changes(e), 1):
        lines.append(f'  z{i+1}−z{i} · '+_spans(spans))
    return tuple(lines)


def _motion(model, e):
    yield from _curves(model)
    if e is not None:
        yield from _examples(model, e)


@lru_cache(maxsize=256)
def _models(history, k, r, c, edges, target, controls):
    if controls:
        return compare(history, k, r, c, target, edges=edges)
    return dict(readings=analyze(calibrate(history, k, r, c, edges=edges), target))


def _setup(pairs, kappa, rho, readings, epsilon, edges, controls, support, target):
    given(edges)
    history = tuple(pairs)
    values = (None,)*len(history) if readings is None else tuple(readings)
    if any(not isinstance(s, Pair) for s in history):
        raise ValueError('expected position pairs')
    if type(controls) is not bool or type(support) is not bool:
        raise ValueError('expected boolean comparison and support flags')
    k, r = distance(kappa), distance(rho, 'zero radius')
    # Validate before cached lookup. A float or boolean can hash like a Fraction.
    if len(values) != len(history) or any(v is not None and
            (type(v) not in (F, int) or abs(v) > r) for v in values):
        raise ValueError('supply one zero reading in [−ρ,ρ] or ? per check')
    if epsilon is not None and (type(epsilon) not in (int, F) or not 0 <= epsilon <= 2*r):
        raise ValueError('expected exact zero reading error ε in [0,2ρ] µm')
    if support and epsilon is None:
        raise ValueError('supply --epsilon with --support')
    return _models(history, k, r, values, tuple(edges) if edges is not None else None,
                   target, controls)


def calibration(pairs, kappa, rho, readings=None, epsilon=None, *, edges=None,
                controls=False, support=False):
    """Check calibration only. Always derive both motion bounds before the target."""
    checks = _setup(pairs, kappa, rho, readings, epsilon, edges, controls, support, None)
    model = checks['readings'].model
    lines = [*_inputs(model, edges), *_motion(model, epsilon)]
    for mode, check in checks.items():
        lines.append(LABELS[mode])
        lines.append('  History ε '+threshold(check.thresholds(())['history']))
        if epsilon is not None:
            here = _at(check, epsilon)
            lines.extend(_epsilon(_bands(here, epsilon)))
            for p in here.pieces:
                lines.append(f'  Example m {show(p.m)}, p {show(p.p)}')
                lines.extend(_witness(model, epsilon, p.witness))
            if support and mode == 'readings':
                lines.append('  Individual ranges, dependent · '+_parts(model.sections(epsilon)))
    return lines


def _points(check, group, e, choice, horizontal, measurement, limit, ids):
    here = _at(check, e)
    yield from _epsilon(_bands(here, e))
    if not here.pieces:
        return
    yield f'Tile example | none | lower | two | all | least | saved {choice}'
    for p in here.pieces:
        state, rows = (('impossible target', []) if p.masks is None else audit(group, p.masks, choice))
        yield f'Tile {p.tile} · m {show(p.m)}, p {show(p.p)} | {state}'
        if ids and group.size and p.masks is not None:
            yield '  saved order IDs '+_items(r[2] for r in rows)
        yield from _witness(check.model, e, p.witness)
        if p.masks is not None:
            yield from _records(rows[:limit], *check.target.at(p.m, p.p), choice, horizontal, measurement)


def query(pairs, kappa, rho, readings, target, epsilon=None, *, edges=None, controls=False,
          choice='two', horizontal='hidden', problem='pairs', measurement='position', site=None,
          order=None, ids=False, limit=1, support=False):
    """Exact schedules and one simultaneous calibration in each reachable target tile."""
    if not isinstance(target, Target) or choice not in COUNTS or horizontal not in HORIZONTAL:
        raise ValueError('expected a target, valid saved counts and horizontal alignment')
    if type(limit) is not int or limit < 0 or order is not None and type(order) is not int:
        raise ValueError('expected a nonnegative example limit and an integer order')
    if problem not in PROBLEMS or measurement not in ('position', 'combined'):
        raise ValueError('unknown problem or measurement')
    checks = _setup(pairs, kappa, rho, readings, epsilon, edges, controls, support, target)
    model = checks['readings'].model
    site = _map(site)
    group = selection(problem, measurement, horizontal, site, order)
    scope = f'{site[0].title()} {show(site[1])} mm · ' if site else ''
    if order is not None:
        scope += f'order {order} · '
    lines = [f'{problem} · {measurement} · x {horizontal} · {scope}eligible orders {group.size}',
             *_inputs(model, edges),
             f'Target · s in [{show(target.a)}, {show(target.b)}] · |λ| ≤ {show(target.nu)}'
             f' · {target.direction} · ℓ {show(target.ell)} · η {show(target.eta)}',
             f'Both starts and four movements · saved {CHOICES[choice]}', *GUIDE,
             *_motion(model, epsilon)]
    for mode, check in checks.items():
        lines.append(LABELS[mode])
        lines.extend(_epsilon(_timeline(check, group, choice, ids)))
        if support and mode == 'readings' and group.numbers:
            lines.extend(_epsilon(_support(check, group, choice, epsilon)))
        if epsilon is not None:
            lines.extend(_points(check, group, epsilon, choice, horizontal, measurement, limit, ids))
    return lines


def main():
    catalog = {n: (history, k, r, c, t) for n, history, k, r, c, t in scenarios()}
    parser = argparse.ArgumentParser(description=__doc__,
        epilog='Use −0.4 at either half step. Attach a negative fraction with = outside a pair.')
    parser.add_argument('--scenario', help='use a named history, cap, radius, readings and target from --list')
    parser.add_argument('--list', action='store_true', help='print example names')
    parser.add_argument('--pair', action='append', type=pair, default=[],
        metavar='"LO HI D+ L+ E+ D- L- E- R+LO R+HI R-LO R-HI"',
        help='repeat in order, N/U/P directions, omit all four raw limits for unrestricted positions')
    parser.add_argument('--mismatch', type=length, help='fixed κ in µm, overrides a named cap')
    parser.add_argument('--rho', type=length, help='fixed zero radius ρ in µm, overrides a named radius')
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--zeros', type=zeros, metavar='"C1 ? C3 ..."',
        help='supply or replace all zero readings, using ? for missing entries')
    group.add_argument('--unread', action='store_true', help='remove all zero readings')
    parser.add_argument('--epsilon', type=length, help='also show settings at this zero reading error ε')
    parser.add_argument('--edges', type=length, nargs=2, metavar=('MINUS', 'PLUS'))
    parser.add_argument('--compare', action='store_true', help='also use each of three change bounds alone')
    parser.add_argument('--calibration', action='store_true', help='check only the calibration history')
    parser.add_argument('--support', action='store_true', help='show marginal zero ranges at --epsilon')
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
    parser.add_argument('--limit', type=int, default=1, help='examples per physical tile at the specified ε')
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
    history, k, r, c, t = args.pair, args.mismatch, args.rho, None, None
    if args.scenario is not None:
        if args.scenario not in catalog or args.pair or specified:
            parser.error('choose a name from --list or supply your own history and target')
        history, cap, radius, c, t = catalog[args.scenario]
        if r is None:
            r = radius
        if k is None:
            k = cap
    if args.zeros is not None or args.unread:
        c = args.zeros
    if k is None or r is None:
        parser.error('supply --mismatch and --rho with your own observations')
    try:
        if args.calibration:
            if (specified or args.map or args.order is not None or args.ids or args.counts != 'two'
                    or args.limit != 1 or args.measurement != 'position'
                    or args.problem != 'pairs' or args.horizontal != 'hidden'):
                parser.error('omit target settings and selection with --calibration')
            lines = calibration(history, k, r, c, args.epsilon, edges=args.edges,
                                controls=args.compare, support=args.support)
        else:
            if t is None:
                if None in values:
                    parser.error('give a scenario or the shift, --bound, --direction, --reading and --radius')
                t = Target(*values)
            lines = query(history, k, r, c, t, args.epsilon, edges=args.edges,
                          controls=args.compare,
                          choice=args.counts, horizontal=args.horizontal, problem=args.problem,
                          measurement=args.measurement, site=args.map, order=args.order,
                          limit=args.limit, ids=args.ids, support=args.support)
    except ValueError as exc:
        parser.error(str(exc))
    print(*lines, sep='\n')


if __name__ == '__main__':
    main()
