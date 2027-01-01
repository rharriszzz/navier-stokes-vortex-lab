"""R438 extended checks. Run each part alone in a fresh bounded process."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter
from fractions import Fraction as F
from itertools import combinations_with_replacement, pairwise, product

from physics_first.ring_lag_reference import U as SHIFT, analyze, calibrate, compare
from physics_first.ring_lag_zero_constraints import R, section
from physics_first.ring_lag_readings_bounds import profile
from physics_first.ring_lag_reference_cases import scenarios
from physics_first.ring_lag_report import contains
from physics_first.ring_lag_steps import Answer, Step
from physics_first.ring_lag_zero import H, Pair
from physics_first.ring_lag_zero_audit import Target
from physics_first.ring_lag_zero_cases import directions, observed
from tests import ring_lag_reference_oracle as proof
from tests.check_ring_lag_mismatch import make
from tests.check_ring_lag_sequence import ORIGIN, largest, marked_history, shifted
from tests.check_ring_lag_steps import archived_targets
from tests.check_ring_lag_bias import _enumerate, error, readings
from tests.test_ring_lag_reference_archive import at_band, direct
from tests.test_ring_lag_zero_archive import clip

raw, paths = proof.raw, proof.paths
events, probes = proof.prior.ordered.events, proof.prior.ordered.probes
N, U, P = raw.DIRECTIONS
PARTS = dict(lattice=6, ranks=16, history=8, cross=16, spacings=16, origins=4, marks=40, reader=40)


def check_fit(model, b, w, counts):
    value, lo, hi, need = proof.validate(model.pairs, model.kappa, model.rho, model.readings,
                                        model.epsilon, b, model.mode, w, origin=model.origin)
    if model.window(i.w for i in w.indicated) != (lo, hi, True, True) or need > b:
        raise ValueError('correction window', model, w)
    counts['witnesses'] += 1
    counts['translated'] += bool(model.shift and w.correction)
    return value


def extreme(model, e, counts):
    peak = model.upper(e)
    if not peak:
        raise ValueError('missing peak')
    tol = F(1, 10**18)
    fit = model.extreme(e, tolerance=tol)
    value = check_fit(model, e, fit, counts)
    if not (value == peak.value if peak.attained else peak.value-tol < value < peak.value):
        raise ValueError('realized limit', fit, peak)
    counts['open_max'] += not peak.attained


def _boxes(positions, c, e, shifts, r, mode):
    """Extremal allowable w for each u on the fine grid."""
    for u in shifts:
        start = -u if mode == 'scale' else 0
        a, b = start-r, start+r
        if c is not None:
            mid = c if mode == 'scale' else c+u
            a, b = max(a, mid-e), min(b, mid+e)
        i, j = bisect_left(positions, a), bisect_right(positions, b)
        yield (positions[i], positions[j-1]) if i < j else None


def lattice(part):
    """Enumerate shifts and raw positions with six subdivisions per 1/160 µm tick.

    Given m,p, every raw relative interval has integral tick ends.
    Difference constraints on 0, ±u (one sign) and three w have simple paths and
    cycles of length at most five. Tightening every strict row by 1/6
    tick preserves feasibility, and distinguishes open integer limits.
    """
    counts = Counter()
    mode = proof.MODES[part//3]
    r = H/2
    grid = 6
    unit = 160*grid
    ticks = range(-96*grid, 96*grid+1)
    shifts = (0, *(s*i for i in range(1, 64*grid+1) for s in (1, -1)))

    def sign(t, m, p):
        if t == 64*grid:
            t = -64*grid
        return N if t < -m else P if t > p else U

    def observation(a, b, u, v):
        zset = []
        for z in ticks:
            x, y = a-z, z-b
            if (0 <= x <= 64*grid and 0 <= y <= 64*grid and abs(x-y) <= k
                    and sign(x, m, p) == u and sign(-y, m, p) == v):
                zset.append(z)
        counts['positions'] += len(ticks)
        counts['allowed'] += len(zset)
        return observed(directions(u, v), F(a, unit), F(b, unit)), tuple(zset)

    for m, p in product((0, 32*grid, 64*grid), repeat=2):
        k = (0, 32, 64)[part % 3]*grid
        edges = F(m, unit), F(p, unit)
        data = []
        for z, x, y in ((-32, 0, 0), (0, 0, 0), (32, 0, 0), (-16, 32, 32),
                        (16, 48, 48), (0, 64, 64), (-32, 64, 32), (-16, 48, 32),
                        (16, 16, 16), (32, 16, 48), (16, 48, 16), (80, 0, 0), (-48, 32, 32)):
            data.append(observation((z+x)*grid, (z-y)*grid, sign(x*grid, m, p), sign(-y*grid, m, p)))
        data.append(observation(0, 0, P, U))
        if len(set(data)) != 14:
            raise ValueError('repeated lattice input')
        indications = (0, 16, None, -32, 32, -16, None, 0, 0, -8, 8, 0, None, -32)
        boxes = {}
        for e in (0, 8, 64):
            for i, ((_, vals), q) in enumerate(zip(data, indications, strict=True)):
                boxes[e, i] = tuple(_boxes(vals, None if q is None else q*grid, e*grid, shifts, 32*grid, mode))
        first = {}
        for indices in product(range(len(data)), repeat=3):
            i, j, l = indices
            e = (0, 8, 64)[sum(indices) % 3]
            h = tuple(data[a][0] for a in indices)
            c = tuple(None if indications[a] is None else F(indications[a], 160) for a in indices)
            model = calibrate(h, F(k, unit), r, c, F(e, 160), edges=edges, mode=mode)
            counts[mode] += 1
            initial, limits = _enumerate(*(boxes[e, a] for a in indices), grid)
            if initial != events(model.first()):
                raise ValueError('first legal shift', model, initial)
            checked = False
            for tick, expected in zip(range(0, 65, 4), limits, strict=True):
                level = F(tick, 160)
                peak = model.upper(level)
                counts['probes'] += 1
                if (peak and peak[:2]) != expected:
                    raise ValueError('lattice peak', indices, level, expected, peak)
                if peak:
                    if not checked:
                        extreme(model, level, counts)
                        checked = True
                    counts['limits'] += 1
                    counts['strict_limits'] += not peak.attained
            counts['strict'] += initial[1]
            counts['positive'] += 0 < initial[0] < 1
            first[i, j, l] = initial, limits
        for (i, j, l), value in first.items():
            if first[l, j, i] != value or first[i, l, j][0] != value[0]:
                raise ValueError('reversal or reordering')
            counts['different_order'] += first[i, l, j] != value
    return counts


def _pinned(spans, mode, reading, anchor, e):
    """Closed indications, one other check pinned to *indicated* zero."""
    if mode == 'scale':
        if anchor is not None and abs(anchor) > e:
            return (), proof.NEVER
        domain = (-2*H, 2*H, True, True)
        if reading is not None:
            domain = clip(domain, (reading-e, reading+e, True, True))
        l, u, floor = -H, H, F(0)
    else:
        domain = (-H, H, True, True)
        if reading is not None and anchor is not None:
            domain = clip(domain, (reading-anchor-2*e, reading-anchor+2*e, True, True))
        l, u = ((-H, H) if reading is None else (reading-e, reading+e))
        floor = max(F(0), abs(anchor)-e) if anchor is not None else F(0)
    if not domain:
        return (), proof.NEVER
    possible = tuple(t for s in spans if (t := clip(s, domain)))
    start = min((max((floor, False), (a-u, not i), (l-b, not j))
                 for a, b, i, j in possible), default=proof.NEVER)
    return possible, start


def ranks(part):
    """Every weak order of bracket and reading contacts on a regular grid.

    Use one of four linear interval patterns per weak order, varying
    the endpoints. The test fixes ε₀ before adding either indication.
    """
    counts = Counter()
    for i, (n, fields) in enumerate(raw.rank_cases()):
        if i % PARTS['ranks'] != part:
            continue
        z = H*(i % 15-7)/4
        a, b = (F(x, 20*n) for x in fields[:2])
        mid = (a+b)/2
        plus, minus = ((z+a, z+b), (z-b, z-a))
        if i % 4 == 1:
            plus = (z+mid, z+mid)
        if i % 4 == 2:
            minus = (z-b, z-mid)
        if i % 4 == 3:
            plus, minus = (z+a, z+mid), (z-mid, z-mid)
        counts['windows'] += 1
        counts['outside'] += abs(z) > H
        for u, v in raw.PAIRS:
            obs = Pair(make(n, fields, u, v), plus, minus)
            history = (ORIGIN, obs) if i % 2 else (obs, ORIGIN)
            counts['directions'] += 1
            for k in (F(0), H/3, H):
                # One raw zero is pinned. The other has an independent R434 projection.
                index = i % 2
                c = readings(i, 2, H)
                q, anchor = c[index], c[1-index]
                e0 = (F(0), H/10, H/2, H, 2*H)[(i+n) % 5]
                # Center before using R434's graph. The new endpoint
                # intervals and both magnitudes then imply |w−z| ≤ h.
                local = translate(obs, -z)
                centered = proof.graph.ranges(proof.graph.prepare((local,), k))
                spans = tuple((a+z, b+z, l, d) for a, b, l, d in centered)
                for mode in proof.MODES:
                    model = calibrate(history, k, H, c, e0, mode=mode)
                    feasible, start = _pinned(spans, mode, q, anchor, e0)
                    if events(model.first()) != start:
                        raise ValueError('distance to pinned check', mode, history, k, c, e0)
                    counts[mode] += 1
                    counts['feasible'] += bool(feasible)
                    counts['disconnected'] += len(feasible) > 1
                    counts['points'] += sum(a == b for a, b, _, _ in feasible)
                    counts['strict'] += start[1]
                    if not feasible:
                        continue
                    b = (start[0]+2*H)/2 if start[1] else start[0]
                    for level in sorted({b, 2*H}):
                        allowed = ((-H-level, H+level, True, True) if mode == 'scale' or q is None
                                   else (q-level-e0, q+level+e0, True, True))
                        wanted = tuple(hit for s in feasible if (hit := clip(s, allowed)))
                        x, _, left, _ = wanted[0]
                        _, y, _, right = wanted[-1]
                        if (model.relative(level)[index] != wanted
                                or model.upper(level)[:2] != max((-x, left), (y, right))):
                            raise ValueError('pinned check', mode, history, k, c, level)
                        counts['limits'] += 1
                    extreme(model, b, counts)
    return counts


def translate(pair, shift):
    return Pair(pair.step, *(tuple(t+shift for t in q) for q in (pair.plus, pair.minus)))


def continuum(model, oracle, counts):
    if events(model.first()) != oracle.start:
        raise ValueError('calibration threshold')
    parts = profile(model.limits, model.maximum)
    proof.check_profile(oracle, parts)
    counts['profiles'] += len(parts)

    def convert(i):
        return (3 if i > 0 else -3) if abs(i) == 6 else i

    rows = tuple(tuple((convert(i), convert(j), u, s) for i, j, u, s in q) for q in model.regions)
    if not proof.graph.equal(rows, oracle.projected()):
        raise ValueError('different joint band and β regions')
    def index(i):
        return (3 if i > 0 else -3) if abs(i) == SHIFT else i

    joint = tuple(tuple((index(i), index(j), u, s) for i, j, u, s in section(q, R, model.maximum))
                  for q in model.joint)
    if not proof.graph.equal(joint, oracle.joint()):
        raise ValueError('different joint band and correction regions')
    counts['regions'] += 2


def history(part):
    """Every unordered pair with repetition from a fixed set of 84 observations."""
    counts = Counter()
    options = []
    for u, v in product((N, U, P), (N, U)):
        full = directions(u, v)
        for a, b in (('0', '0'), ('.2', '-.2'), ('.4', '-.4'), ('.4', '-.2'),
                     ('.2', '-.4'), (('.1', '.3'), ('-.25', '-.05')),
                     (('.2', '.4'), '-.15'), ('.17', ('-.32', '-.17')),
                     (('-.1', '.2'), ('-.3', '0')), (('.2', '.6'), ('-.5', '-.1'))):
            options.append(observed(full, a, b))
        options.extend((observed(full, '.9', '.6'), observed(full, '-.6', '-1.1')))
        split = Step(0, H, Answer(u, F('-.2'), F('.33')), Answer(v, F('.2'), F('.27')))
        options.extend((Pair(split), observed(split, ('.15', '.35'), ('-.18', '-.12'))))
    if len(options) != len(set(options)) or len(options) != 84:
        raise ValueError('generator inventory')
    for i, pair in enumerate(combinations_with_replacement(options, 2)):
        if i % PARTS['history'] != part:
            continue
        for k in (F(0), H/4, H):
            c = readings(i, 2, H)
            e0 = (F(0), H/10, H/2, H, 2*H)[i % 5]
            counts['histories'] += 1
            counts['repeats'] += pair[0] == pair[1]
            for mode in proof.MODES:
                model = calibrate(pair, k, H, c, e0, mode=mode)
                oracle = proof.prepare(pair, k, H, c, e0, mode)
                continuum(model, oracle, counts)
                first = oracle.start
                counts['strict'] += first[1]
                counts['positive'] += 0 < first[0] < 1
                if first == proof.NEVER:
                    continue
                counts['possible'] += 1
                back = calibrate(pair[::-1], k, H, c[::-1], e0, mode=mode)
                for b in probes(2*H, (first[0],)):
                    if not proof.graph.equal(model.at(b), oracle.bands(b)):
                        raise ValueError('bands', pair, k, b)
                    if model.sections(b) != oracle.sections(b) or model.changes(b) != oracle.changes(b):
                        raise ValueError('positions or movements', pair, k, b)
                    if (model.offsets(b) != oracle.offsets(b)
                            or model.relative(b) != oracle.sections(b, relative=True)):
                        raise ValueError('common correction range', pair, k, b)
                    if not paths.admitted(first, b):
                        continue
                    if (back.upper(b)[:2] != model.upper(b)[:2]
                            or events(model.lower(b)) != oracle.lower(b)):
                        raise ValueError('reversal or lower cap', pair, k, b)
                    extreme(model, b, counts)
    return counts


def verify(h, k, r, c, e0, t, counts):
    """Check all entries via absolute mark cells, independently of production tiles."""
    checks = compare(h, k, r, c, e0, t)
    oracles = {}
    counts['histories'] += 1
    for mode, a in checks.items():
        oracle = oracles[mode] = proof.prepare(h, k, r, c, e0, mode)
        expected = oracle.starts(t)
        first = {}
        for tile, cut in zip(a.tiles, a.cuts, strict=True):
            actual = events(cut)
            if actual != oracle.onset(tile.box):
                raise ValueError('tile threshold', h, k, r, c, t, mode, tile, cut)
            if cut:
                first[tile.masks] = min(actual, first.get(tile.masks, proof.NEVER))
                counts['strict'] += not cut.attained
                counts['positive'] += cut.radius > 0
            counts['tiles'] += 1
        if first != {raw.decode(bits): start for bits, start in expected.items()}:
            raise ValueError('absolute thresholds', h, k, r, c, t, mode)
        counts['stages'] += len(a.stages)
        for e in probes(2*r, (s.span.lo for s in a.stages)):
            possible = paths.possible(expected, e)
            now = a.at(e)
            counts['cells'] += 1
            if (now.union != raw.decode(paths.union(possible))
                    or {p.masks for p in now.pieces} != {raw.decode(b) for b in possible}):
                raise ValueError('absolute decisions', h, k, r, c, t, mode, e)
            peak = oracle.peak(e)
            for p in now.pieces:
                if raw.decode(raw.truth(t, p.m, p.p)) != p.masks:
                    raise ValueError('point answer', p)
                value = check_fit(a.model, e, p.witness, counts)
                if not (value < peak[0] or peak[1] and value == peak[0]):
                    raise ValueError('change cap', p)
                counts['assignments'] += 1
            if now.union is not None:
                counts['no_joint'] += now.joint is None
                counts['possible'] += 1
    for b in probes(2*r, (s.span.lo for a in checks.values() for s in a.stages)):
        x, y = (next(s for s in a.stages if contains(s.span, b)) for a in checks.values())
        if b == 0 and x.tiles != y.tiles:
            raise ValueError('changed zero-bound decisions')
        counts['fixed_only_tiles'] += len(set(x.tiles)-set(y.tiles))
        counts['scale_only_tiles'] += len(set(y.tiles)-set(x.tiles))
        counts['different_union'] += x.union != y.union
        counts['fixed_only_target'] += x.union is not None and y.union is None
        counts['scale_only_target'] += x.union is None and y.union is not None
        counts['fixed_only_history'] += bool(x.tiles) and not y.tiles
        counts['scale_only_history'] += not x.tiles and bool(y.tiles)
    return checks, oracles


def cross(part):
    counts = Counter()
    cases = list(scenarios())
    for i, t in enumerate(archived_targets()):
        if i % PARTS['cross'] == part:
            for _, _, h, k, r, c, e0, _ in cases:
                verify(h, k, r, c, e0, t, counts)
    return counts


def pinned(h, k, r, c, e, mode, m, p, path, b):
    """Intersect the correction windows for a supplied physical trajectory."""
    current = ((-b, b, True, True),)
    for pair, z, reading in zip(h, path, c, strict=True):
        raw_zero = at_band(pair, k, m, p)
        if mode == 'fixed':
            if not any(raw.inside(s, z) for s in raw_zero):
                return ()
        else:
            shifted = [(z-v, z-u, t, s) for u, v, s, t in raw_zero]
            current = proof.graph.merged(q for x, y in product(current, shifted) if (q := clip(x, y)))
        if reading is not None:
            room = z-reading-e, z-reading+e, True, True
            current = tuple(q for x in current if (q := clip(x, room)))
    return current


def spacings(part):
    counts = Counter()
    targets = archived_targets()
    for i in range(part, 4096, PARTS['spacings']):
        h, k, pin, path, displaced = shifted(i)
        r = max(map(abs, path)) if i % 2 else H
        c = readings(i, len(h), r)
        e0 = (F(0), r/10, r/2, r, 2*r)[i % 5]
        b = max(F(0), error(c, path)-e0)
        checks, oracles = verify(h, k, r, c, e0, targets[(i*83+7) % len(targets)], counts)
        counts['observations'] += len(h)
        counts['omitted'] += c.count(None)
        counts['repeated'] += len(set(h)) < len(h)
        counts['displaced'] += displaced
        counts['equal_cap'] += k == 0
        counts['free_cap'] += k == H
        for mode, a in checks.items():
            model = a.model
            oracle = oracles[mode]
            continuum(model, oracle, counts)
            for bound in sorted({b, 2*r}):
                allowed = pinned(h, k, r, c, e0, mode, *pin, path, bound)
                try:
                    w = model.realize(*pin, bound, zeros=path)
                except ValueError:
                    if allowed:
                        raise
                    counts['incompatible'] += 1
                else:
                    if not any(raw.inside(t, w.correction) for t in allowed):
                        raise ValueError('incorrectly accepted proposed physical path')
                    value = check_fit(model, bound, w, counts)
                    if value != largest(path) or tuple(q.z for q in w.steps) != path:
                        raise ValueError('given positions changed')
                    counts['given'] += 1
                    counts['moving'] += bool(value)
            expected = direct(h, k, r, c, e0, mode, *pin)
            known = calibrate(h, k, r, c, e0, edges=pin, mode=mode)
            if not (expected == known.offsets(2*r) == oracle.offsets(2*r, paths.pin(*pin))):
                raise ValueError('direct interval test', i)
            back = calibrate(h[::-1], k, r, c[::-1], e0, mode=mode)
            if analyze(back, a.target).stages != a.stages:
                raise ValueError('reversal', i)
            cuts = {s.span.lo for s in a.stages} | {b}
            for level in probes(2*r, cuts):
                zones = model.at(level)
                if (not proof.graph.equal(zones, oracle.bands(level))
                        or not proof.graph.equal(zones, back.at(level))):
                    raise ValueError('bands', i, level)
                counts['bands'] += 1
            sets = model.sections(b)
            if (sets != oracle.sections(b) or model.changes(b) != oracle.changes(b)
                    or (sets[::-1] if sets is not None else None) != back.sections(b)):
                raise ValueError('positions or signed movements', i)
            if model.offsets(b) != oracle.offsets(b) or model.relative(b) != oracle.sections(b, relative=True):
                raise ValueError('common shift', i)
            if events(model.lower(b)) != oracle.lower(b):
                raise ValueError('smallest feasible cap', i)
            if sets is not None:
                extreme(model, b, counts)
            if len(h) >= 4:
                other_h = (h[0], h[2], h[1], *h[3:])
                other_c = (c[0], c[2], c[1], *c[3:])
                other = calibrate(other_h, k, r, other_c, e0, mode=mode)
                counts['permutations_'+mode] += 1
                if analyze(other, a.target).stages != a.stages:
                    raise ValueError('permuted records must retain their own readings')
                alternate = proof.prepare(other_h, k, r, other_c, e0, mode)
                value = other.upper(b)
                if alternate.peak(b) != (value[:2] if value else None):
                    raise ValueError('permuted upper limit')
                counts['different_limit_'+mode] += alternate.peak(b) != oracle.peak(b)
    return counts


def origins(part):
    """Translate endpoints, indications and the physical interval together."""
    from physics_first.ring_lag_reference_paths import exclusive

    delta = (F(7, 13), F(-19, 3), H+F(1, 10**18), F(-1, 10**18))[part]
    counts = Counter()

    def moved(sets):
        if sets is None:
            return None
        return tuple(tuple((a+delta, b+delta, i, j) for a, b, i, j in group) for group in sets)

    for _, _, h, k, r, c, e, t in scenarios():
        translated = tuple(translate(q, delta) for q in h)
        readings = tuple(z+delta if z is not None else None for z in c)
        old = compare(h, k, r, c, e, t)
        new = compare(translated, k, r, readings, e, t, origin=delta)
        for mode in proof.MODES:
            a, d = old[mode], new[mode]
            if a.stages != d.stages or a.cuts != d.cuts or a.model.limits != d.model.limits:
                raise ValueError('changed decision or motion under origin shift', h, mode)
            if exclusive(a.model) != exclusive(d.model):
                raise ValueError('changed exclusive path set')
            q = proof.prepare(translated, k, r, readings, e, mode, origin=delta)
            continuum(d.model, q, counts)
            counts['comparisons'] += 1
            levels = {v for part in a.stages for v in part.span[:2]}
            levels.update(v for p in profile(a.model.limits, 2*r) for v in p.span[:2])
            for b in probes(2*r, levels):
                x, y = a.model, d.model
                if (x.lower(b) != y.lower(b) or x.upper(b) != y.upper(b)
                        or x.offsets(b) != y.offsets(b) or x.changes(b) != y.changes(b)
                        or moved(x.sections(b)) != y.sections(b) or moved(x.relative(b)) != y.relative(b)
                        or y.sections(b) != q.sections(b) or y.relative(b) != q.sections(b, relative=True)
                        or not proof.graph.equal(x.at(b), y.at(b))):
                    raise ValueError('origin shift changed a difference', h, b)
                counts['probes'] += 1
                for piece in a.at(b).pieces:
                    v = piece.witness
                    z = tuple(item.z+delta for item in v.steps)
                    check = y.realize(v.m, v.p, b, zeros=z, correction=v.correction)
                    check_fit(y, b, check, counts)
                    for item, other in zip(v.steps, check.steps, strict=True):
                        if other != (item.z+delta, item.x, item.y, item.r_plus+delta, item.r_minus+delta):
                            raise ValueError('lost a translated physical endpoint')
                        counts['pairs'] += 1
                    for row, match in zip(v.indicated, check.indicated, strict=True):
                        if tuple(t+delta for t in row) != match:
                            raise ValueError('lost a translated indicated endpoint')
    return counts


def marks(part):
    """R433 absolute mark inventory with both choices of endpoint reference.

    Check every bit at the given setting. Also re-read every extra match
    at an actual band attaining that bit, even if no tile has the full list.
    """
    from physics_first.ring_lag_edges import possible
    from tests import ring_lag_edges_cycles as prior
    from tests.check_ring_lag_plan import read_marks
    from tests.test_ring_hidden_archive import geometry

    counts = Counter()
    for i, setting in enumerate(prior.parameters()):
        if i % PARTS['marks'] != part:
            continue
        a, b, v, m, p, d = setting
        unit, atoms = prior.cells(*setting)
        n = len(atoms)
        j = (i//4) % n
        if i % 4 == 0:
            ell, eta = F(0), H
        elif i % 4 == 1:
            ell, eta = prior.previous.arc(unit, atoms, j, j)
        else:
            start, end = (n-1, 0) if i % 4 == 2 else (j, (j+n//2) % n)
            ell, eta = prior.previous.arc(unit, atoms, start, end)
        t = Target(a, b, v, d, ell, eta)
        h, k, required, path = marked_history(i, m, p)
        r, delta = max(map(abs, path)), largest(path)
        # A fixed known w fits both at u=0. At this same w ask for
        # a nonzero correction whenever the individual windows allow one.
        scale = (F(0), F(1, 4), F(1, 2), F(1))[(i//3) % 4]
        e0 = r*scale
        budget = (e0, r, 2*r)[(i//5) % 3]
        c = tuple(None if (i+3*j) % 7 == 0 else (1-scale)*z for j, z in enumerate(path))
        counts['missing'] += c.count(None)
        counts['exact_zeros'] += not e0
        expected = raw.truth(t, m, p)
        if expected is None or expected != prior.answer(*setting, ell, eta):
            raise ValueError('original absolute report')
        counts[d] += 1
        counts['at_bound'] += required == k
        counts['moving'] += delta > 0
        counts['exact'] += eta == 0
        counts['observations'] += len(h)
        unions = []
        for mode in proof.MODES:
            model = calibrate(h, k, r, c, e0, mode=mode)
            interval = model.window(path, budget)
            u = max(interval[:2], key=abs)
            positions = tuple(w+u for w in path) if mode == 'scale' else path
            original = model.realize(m, p, budget, zeros=positions, correction=u)
            if tuple(q.w for q in original.indicated) != path:
                raise ValueError('changed the proposed indicated positions')
            counts['shifted_'+mode] += bool(u)
            if check_fit(model, budget, original, counts) != delta:
                raise ValueError('original path')
            reached = analyze(model, t).at(budget)
            choices = {(m, p): expected}
            for q in reached.pieces:
                check_fit(model, budget, q.witness, counts)
                truth = raw.truth(t, q.m, q.p)
                if raw.decode(truth) != q.masks:
                    raise ValueError('tile sample', t, q)
                choices[q.m, q.p] = truth
                counts['tile_witnesses'] += 1
            union = paths.union(choices.values())
            if raw.decode(union) != reached.union:
                raise ValueError('union with original setting', t, m, p)
            unions.append(union)
            counts['extra_reports'] += union != expected
            counts['no_joint'] += reached.joint is None
            for bit, (key, number) in enumerate(raw.graph.OPTIONS):
                flag = 1 << bit
                if expected & flag or not union & flag:
                    x, y = m, p
                else:
                    x, y = next(pt for pt, bits in choices.items() if bits and bits & flag)
                    counts['extra_matches'] += 1
                item = possible(geometry()[number], *t.at(x, y), key)
                if bool(item) != bool(union & flag):
                    raise ValueError('missing mark decision', t, number, key)
                if not item:
                    counts['excluded'] += 1
                    continue
                read_marks(number, a, b, v, eta, key, 'reading', item)
                if item.ell != ell:
                    raise ValueError('different reading')
                lags = item.marks.a.lag, item.marks.b.lag
                for lag in lags:
                    if raw.direction(lag, x, y) != d or raw.distance(lag, ell) > eta:
                        raise ValueError('wrong report', item)
                counts['constructed'] += 1
                counts['distinct'] += lags[0] != lags[1]
                counts['across_wrap'] += abs(lags[0]-lags[1]) > H
                counts['opposite'] += lags[0]*lags[1] < 0
        counts['fixed_only'] += (unions[0] & ~unions[1]).bit_count()
        counts['scale_only'] += (unions[1] & ~unions[0]).bit_count()
        counts['changed'] += unions[0] != unions[1]
    return counts


def reader(part):
    from tests.ring_lag_reference_reader import reader as inspect

    return inspect(part, PARTS['reader'])


def main():
    if not __debug__:
        raise RuntimeError('the profile proof requires assertions')
    jobs = {}
    for fn in (lattice, ranks, history, cross, spacings, origins, marks, reader):
        for part in range(PARTS[fn.__name__]):
            jobs[fn.__name__+str(part)] = lambda f=fn, i=part: f(i)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('part', choices=jobs)
    print(dict(jobs[parser.parse_args().part]()))


if __name__ == '__main__':
    main()
