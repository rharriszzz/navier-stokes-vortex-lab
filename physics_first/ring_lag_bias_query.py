"""Compare a single unknown correction with a separate one at each measured check."""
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
from .ring_lag_bias import Pair
from .ring_lag_bias_audit import compare
from .ring_lag_bias_cases import scenarios
from .ring_lag_readings_bounds import profile
from .ring_lag_readings_query import _formula, zeros
from .ring_lag_report_query import audit, notation, selection
from .ring_lag_sequence_query import _at, _bands, _parts, _support, _timeline
from .ring_lag_steps import DIRECTIONS
from .ring_lag_zero_audit import COUNTS, Target
from .ring_lag_zero_query import GUIDE, _items, _settings, _spans, pair
from .ring_signs_query import length

LABELS = dict(shared='One common correction u', separate='Separate corrections at measured checks')
NEAR = F(1, 10**6)


def _beta(lines):
    """Relabel the parameter of the R435 table templates."""
    for line in lines:
        yield line.replace('Δ', 'β')


def _inputs(model, edges):
    yield (f'ρ = {show(model.rho)} · fixed ε₀ = {show(model.epsilon)}'
           f' · correction bound β in [0, {show(model.maximum)}]')
    values = _items('?' if c is None else show(c) for c in model.readings)
    yield f'Readings in order · {values} · ? means unobserved'
    yield from _settings(model.pairs, model.kappa, edges)


@lru_cache(maxsize=1024)
def _curves(model):
    spans = profile(model.limits, model.maximum)
    lines = ['β range | bound on every fit | limiting signed change']
    if not spans:
        lines.append('  impossible history')
    for s, line, i, sign in spans:
        label = 'none' if not i else (f'z{i+1}−z{i}' if sign > 0 else f'z{i}−z{i+1}')
        formula = _formula(line).replace('ε', 'β')
        lines.append(f'  {notation(s)} | D {"<" if line.strict else "≤"} {formula} | {label}')
    return tuple(lines)


def _witness(model, witness):
    steps = witness.steps
    distance = max((abs(t.z-s.z) for s, t in pairwise(steps)), default=F(0))
    spread, need, together = model.requirements(t.z for t in steps)
    label = 'separate' if model.separate else 'u '+show(witness.correction)
    shared = 'never' if together is None else show(together)
    yield (f'  D {show(distance)} · {label} · spread {show(spread)}'
           f' · least β for this path · shared {shared}, separate {show(need)}')
    for i, ((z, x, y, a, b), c, v) in enumerate(
            zip(steps, model.readings, witness.corrections, strict=True), 1):
        info = 'unread' if c is None else f'correction {show(v)}, residual {show(z-c-v)}'
        yield (f'  pair {i} · z {show(z)} · r+ {show(a)}, r− {show(b)}'
               f' · x+ {show(x)}, x− {show(y)} · difference {show(abs(x-y))} · {info}')
    yield '  Signed changes · '+_items(show(t.z-s.z) for s, t in pairwise(steps))


@lru_cache(maxsize=2048)
def _examples(model, b):
    lower, upper = model.lower(b), model.upper(b)
    lines = [f'Calibration at β = {show(b)}']
    if upper is None:
        return (*lines, '  impossible history')
    if model.separate:
        lines.append(f'  Equivalent individual allowance {show(min(model.maximum, b+model.epsilon))}')
    else:
        lines.append('  Possible u · '+_spans(model.offsets(b)))
    lines.append(f'  A fit exists for change caps {threshold(lower)} · every fit has D '
                 f'{"≤" if upper.attained else "<"} {show(upper.value)}')
    d = lower.radius if lower.attained else min(lower.radius+NEAR/2, model.maximum)
    for label, included, fit in (('Small', lower.attained, model.fit(b, d)),
                                 ('Large', upper.attained, model.extreme(b, tolerance=NEAR))):
        contact = 'attained' if included else f'within {show(NEAR)} µm of excluded limit'
        lines.append(f'  {label} change · {contact} · m {show(fit.m)}, p {show(fit.p)}')
        lines.extend(_witness(model, fit))
    for i, spans in enumerate(model.changes(b), 1):
        lines.append(f'  z{i+1}−z{i} · '+_spans(spans))
    return tuple(lines)


def _motion(check, b):
    yield LABELS[check.mode]
    yield from _curves(check.model)
    if b is not None:
        yield from _examples(check.model, b)


@lru_cache(maxsize=512)
def _models(history, k, r, c, epsilon, target, edges):
    return compare(history, k, r, c, epsilon, target, edges=edges)


def _setup(pairs, kappa, rho, readings, epsilon, beta, edges, support, target):
    given(edges)
    history = tuple(pairs)
    values = (None,)*len(history) if readings is None else tuple(readings)
    if any(not isinstance(s, Pair) for s in history):
        raise ValueError('expected position pairs')
    if type(support) is not bool:
        raise ValueError('expected a boolean support flag')
    k, r = distance(kappa), distance(rho, 'zero radius')
    # Validate before cache lookup. Floats and booleans can hash like exact rationals.
    if len(values) != len(history) or any(v is not None and
            (type(v) not in (F, int) or abs(v) > r) for v in values):
        raise ValueError('supply one zero reading in [−ρ,ρ] or ? per check')
    if type(epsilon) not in (int, F) or not 0 <= epsilon <= 2*r:
        raise ValueError('expected an exact individual allowance ε₀ in [0,2ρ] µm')
    if beta is not None and (type(beta) not in (int, F) or not 0 <= beta <= 2*r):
        raise ValueError('expected an exact correction bound β in [0,2ρ] µm')
    if support and beta is None:
        raise ValueError('supply --beta with --support')
    return _models(history, k, r, values, F(epsilon), target, tuple(edges) if edges is not None else None)


MOTION = 'D is the largest absolute change between consecutive checks. All lengths in µm.'


def calibration(pairs, kappa, rho, readings=None, epsilon=0, beta=None, *, edges=None, support=False):
    """Check the history without using any target."""
    checks = _setup(pairs, kappa, rho, readings, epsilon, beta, edges, support, None)
    lines = [*_inputs(checks['shared'].model, edges), MOTION]
    for check in checks.values():
        lines.extend(_motion(check, beta))
        lines.append('  History β '+threshold(check.thresholds(())['history']))
        if beta is not None:
            here = _at(check, beta)
            lines.extend(_beta(_bands(here, beta)))
            for p in here.pieces:
                lines.append(f'  Example m {show(p.m)}, p {show(p.p)}')
                lines.extend(_witness(check.model, p.witness))
            if support:
                lines.append('  Individual ranges, dependent · '+_parts(check.model.sections(beta)))
    return lines


def _points(check, group, b, choice, horizontal, measurement, limit, ids):
    here = _at(check, b)
    yield from _beta(_bands(here, b))
    if not here.pieces:
        return
    yield f'Tile example | none | lower | two | all | least | saved {choice}'
    for p in here.pieces:
        state, rows = (('impossible target', []) if p.masks is None else audit(group, p.masks, choice))
        yield f'Tile {p.tile} · m {show(p.m)}, p {show(p.p)} | {state}'
        if ids and group.size and p.masks is not None:
            yield '  saved order IDs '+_items(r[2] for r in rows)
        if not check.model.separate:
            allowed = check.model.offsets(b, check.tiles[p.tile-1].box)
            yield '  Possible u in this tile · '+_spans(allowed)
        yield from _witness(check.model, p.witness)
        if p.masks is not None:
            yield from _records(rows[:limit], *check.target.at(p.m, p.p), choice, horizontal, measurement)


def query(pairs, kappa, rho, readings, target, epsilon=0, beta=None, *, edges=None,
          choice='two', horizontal='hidden', problem='pairs', measurement='position', site=None,
          order=None, ids=False, limit=1, support=False):
    """Exact schedules and one simultaneous calibration in each reachable target tile."""
    if not isinstance(target, Target) or choice not in COUNTS or horizontal not in HORIZONTAL:
        raise ValueError('expected a target, valid saved counts and horizontal alignment')
    if type(ids) is not bool:
        raise ValueError('expected a boolean order ID flag')
    if type(limit) is not int or limit < 0 or order is not None and type(order) is not int:
        raise ValueError('expected a nonnegative example limit and an integer order')
    if problem not in PROBLEMS or measurement not in ('position', 'combined'):
        raise ValueError('unknown problem or measurement')
    checks = _setup(pairs, kappa, rho, readings, epsilon, beta, edges, support, target)
    model = checks['shared'].model
    site = _map(site)
    group = selection(problem, measurement, horizontal, site, order)
    scope = f'{site[0].title()} {show(site[1])} mm · ' if site else ''
    if order is not None:
        scope += f'order {order} · '
    lines = [f'{problem} · {measurement} · x {horizontal} · {scope}eligible orders {group.size}',
             *_inputs(model, edges),
             f'Target · s in [{show(target.a)}, {show(target.b)}] · |λ| ≤ {show(target.nu)}'
             f' · {target.direction} · ℓ {show(target.ell)} · η {show(target.eta)}',
             f'Both starts and four movements · saved {CHOICES[choice]}', *GUIDE, MOTION]
    for check in checks.values():
        lines.extend(_motion(check, beta))
        lines.extend(_beta(_timeline(check, group, choice, ids)))
        if support and group.numbers:
            lines.extend(_beta(_support(check, group, choice, beta)))
        if beta is not None:
            lines.extend(_points(check, group, beta, choice, horizontal, measurement, limit, ids))
    return lines


def main():
    catalog = {n: (history, k, r, c, e, t) for n, _, history, k, r, c, e, t in scenarios()}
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
    parser.add_argument('--epsilon', type=length, help='fix individual allowance ε₀ in µm, default 0 or named value')
    parser.add_argument('--beta', type=length, help='also show settings at this correction bound β in µm')
    parser.add_argument('--edges', type=length, nargs=2, metavar=('MINUS', 'PLUS'))
    parser.add_argument('--calibration', action='store_true', help='check only the calibration history')
    parser.add_argument('--support', action='store_true', help='show marginal zero ranges at --beta')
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
    parser.add_argument('--limit', type=int, default=1, help='examples per physical tile at the specified β')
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
    e = F(0)
    if args.scenario is not None:
        if args.scenario not in catalog or args.pair or specified:
            parser.error('choose a name from --list or supply your own history and target')
        history, cap, radius, c, e, t = catalog[args.scenario]
        if r is None:
            r = radius
        if k is None:
            k = cap
    if args.epsilon is not None:
        if e and args.epsilon != e:
            parser.error('use the base scenario name when changing its individual allowance')
        e = args.epsilon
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
            lines = calibration(history, k, r, c, e, args.beta, edges=args.edges,
                                support=args.support)
        else:
            if t is None:
                if None in values:
                    parser.error('give a scenario or the shift, --bound, --direction, --reading and --radius')
                t = Target(*values)
            lines = query(history, k, r, c, t, e, args.beta, edges=args.edges,
                          choice=args.counts, horizontal=args.horizontal, problem=args.problem,
                          measurement=args.measurement, site=args.map, order=args.order,
                          limit=args.limit, ids=args.ids, support=args.support)
    except ValueError as exc:
        parser.error(str(exc))
    print(*lines, sep='\n')


if __name__ == '__main__':
    main()
