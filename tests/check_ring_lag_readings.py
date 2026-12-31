"""R436 extended checks. Run each part alone in a fresh bounded process."""
import argparse
from collections import Counter
from fractions import Fraction as F
from itertools import combinations_with_replacement, pairwise, product

from physics_first.ring_lag_readings import calibrate
from physics_first.ring_lag_readings_audit import analyze, compare
from physics_first.ring_lag_readings_bounds import profile
from physics_first.ring_lag_readings_cases import scenarios
from physics_first.ring_lag_report import contains
from physics_first.ring_lag_steps import Answer, Step
from physics_first.ring_lag_zero import H, Pair
from physics_first.ring_lag_zero_audit import Target
from physics_first.ring_lag_zero_cases import directions, observed
from tests import ring_lag_readings_oracle as proof
from tests.check_ring_lag_mismatch import make
from tests.check_ring_lag_sequence import ORIGIN, largest, marked_history, shifted
from tests.check_ring_lag_steps import archived_targets
from tests.test_ring_lag_readings_archive import direct
from tests.test_ring_lag_zero_archive import clip

raw, paths = proof.raw, proof.paths
events, probes = proof.ordered.events, proof.ordered.probes
N, U, P = raw.DIRECTIONS
PARTS = dict(lattice=3, ranks=8, history=2, cross=10, spacings=8, marks=24, reader=8)


def check_fit(model, e, w, counts):
    value, missed = proof.validate(model.pairs, model.kappa, model.rho, model.readings, e, w)
    counts['witnesses'] += 1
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


def lattice(part):
    """All triples of twelve records per fixed band. Enumerate raw zeros as integers.

    One tick is 1/160 µm. Single-pair bounds are multiples of 8 ticks,
    including mismatch midpoints. Use readings on that grid. Test ε every
    4 ticks, so the first and last legal tick in each set determine its
    true ends and flags. This also represents isolated points. With
    known edges, neighbors can be combined freely for the upper bound.
    """
    counts = Counter()
    r = H/2
    ticks = range(-32, 33)

    def sign(t, m, p):
        if t == 64:
            t = -64
        return N if t < -m else P if t > p else U

    def observation(a, b, u, v):
        zset = []
        for z in ticks:
            x, y = a-z, z-b
            if (0 <= x <= 64 and 0 <= y <= 64 and abs(x-y) <= k
                    and sign(x, m, p) == u and sign(-y, m, p) == v):
                zset.append(z)
        counts['positions'] += len(ticks)
        counts['allowed'] += len(zset)
        return observed(directions(u, v), F(a, 160), F(b, 160)), tuple(zset)

    def box(vals, c, error):
        live = [v for v in vals if c is None or abs(v-c) <= error]
        if not live:
            return None
        lo, hi = min(live), max(live)
        if lo % 4 > 1 or hi % 4 in (1, 2):
            raise ValueError('off grid')
        return lo//4*4, -(-hi//4)*4, lo % 4 == 0, hi % 4 == 0

    for m, p in product((0, 32, 64), repeat=2):
        k = (0, 32, 64)[part]
        edges = F(m, 160), F(p, 160)
        data = []
        for z, x, y in ((-32, 0, 0), (0, 0, 0), (32, 0, 0), (-16, 32, 32),
                        (16, 48, 48), (0, 64, 64), (-32, 64, 32), (-16, 48, 32),
                        (16, 16, 16), (32, 16, 48), (16, 48, 16)):
            data.append(observation(z+x, z-y, sign(x, m, p), sign(-y, m, p)))
        data.append(observation(0, 0, P, U))
        if len(set(data)) != 12:
            raise ValueError('repeated lattice input')
        indications = (0, 16, None, -32, 32, -16, None, 0, 0, -8, 8, 0)
        errors = range(0, 65, 4)
        boxes = [[box(s, v, e) for e in errors] for (_, s), v in zip(data, indications, strict=True)]
        first = {}
        for i, j, l in product(range(len(data)), repeat=3):
            h = tuple(data[a][0] for a in (i, j, l))
            c = tuple(None if indications[a] is None else F(indications[a], 160) for a in (i, j, l))
            model = calibrate(h, F(k, 160), r, c, edges=edges)
            counts['histories'] += 1
            initial = proof.NEVER
            limits = []
            for tick, a, b, d in zip(errors, boxes[i], boxes[j], boxes[l], strict=True):
                e = F(tick, 160)
                peak = model.upper(e)
                counts['probes'] += 1
                if not (a and b and d):
                    if peak:
                        raise ValueError('empty raw lattice')
                    continue
                if initial == proof.NEVER:
                    initial = (F(tick//8, 20), tick % 8 != 0)
                    extreme(model, e, counts)
                sides = [(F(v[1]-u[0], 160), u[2] and v[3]) for u, v in ((a, b), (b, a), (b, d), (d, b))]
                if not peak or peak[:2] != max(sides):
                    raise ValueError('peak on lattice', i, j, l, e, sides, peak)
                limits.append(peak[:2])
                counts['limits'] += 1
                counts['strict_limits'] += not peak.attained
            if initial != events(model.first()):
                raise ValueError('first reading error on lattice', model, initial)
            counts['strict'] += initial[1]
            counts['positive'] += 0 < initial[0] < 1
            first[i, j, l] = initial, tuple(limits)
        for (i, j, l), value in first.items():
            if first[l, j, i] != value or first[i, l, j][0] != value[0]:
                raise ValueError('reversal or reordering')
            counts['different_order'] += first[i, l, j] != value
    return counts


def readings(i, size, r):
    """A fixed rule on the index and radius only. Never use the fitted path."""
    return tuple(None if (i+3*j) % 7 == 0 else r*((i*17+j*31) % 15-7)/7
                 for j in range(size))


def error(c, path):
    return max((abs(q-z) for q, z in zip(c, path, strict=True) if q is not None), default=F(0))


def ranks(part):
    """Every weak order of bracket and reading contacts on a regular grid.

    Use one of four linear interval patterns per weak order, varying
    the endpoints. This is a set of tests, not a classification of raw positions.
    """
    counts = Counter()
    for i, (n, fields) in enumerate(raw.rank_cases()):
        if i % PARTS['ranks'] != part:
            continue
        z = H*(i % 7-3)/7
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
        for u, v in raw.PAIRS:
            obs = Pair(make(n, fields, u, v), plus, minus)
            history = (ORIGIN, obs) if i % 2 else (obs, ORIGIN)
            counts['directions'] += 1
            for k in (F(0), H/3, H):
                # One raw zero is pinned. The other has an independent R434 projection.
                index = i % 2
                c = readings(i, 2, H)
                q, anchor = c[index], c[1-index]
                model = calibrate(history, k, H, c)
                spans = proof.graph.ranges(proof.graph.prepare((obs,), k))
                lo = abs(anchor) if anchor is not None else F(0)
                start = min((max(proof.ALWAYS, (a-q, not l), (q-b, not t)) if q is not None
                             else proof.ALWAYS for a, b, l, t in spans), default=proof.NEVER)
                expected = max((lo, False), start)
                if events(model.first()) != expected:
                    raise ValueError('distance to a pinned observation', history, k, c)
                counts['histories'] += 1
                counts['feasible'] += bool(spans)
                counts['disconnected'] += len(spans) > 1
                counts['points'] += sum(a == b for a, b, _, _ in spans)
                counts['strict'] += expected[1]
                if not spans:
                    continue
                e = (expected[0]+2*H)/2 if expected[1] else expected[0]
                for level in {e, 2*H}:
                    allowed = (-H, H, True, True) if q is None else (q-level, q+level, True, True)
                    wanted = tuple(hit for s in spans if (hit := clip(s, allowed)))
                    a, _, l, _ = wanted[0]
                    _, b, _, t = wanted[-1]
                    if (model.sections(level)[index] != wanted
                            or model.upper(level)[:2] != max((-a, l), (b, t))):
                        raise ValueError('one pinned endpoint', history, k, c, level)
                    counts['limits'] += 1
                extreme(model, e, counts)
    return counts


def continuum(model, oracle, counts):
    if events(model.first()) != oracle.start:
        raise ValueError('calibration threshold')
    for key, limits in (('sharp', model.limits), ('intervals', model.independent)):
        parts = profile(limits, model.maximum)
        proof.check_profile(oracle, parts, key == 'intervals')
        counts[key] += len(parts)


def history(part):
    """Every unordered pair with repetition from a fixed set of 72 observations."""
    counts = Counter()
    options = []
    for u, v in product((N, U, P), (N, U)):
        full = directions(u, v)
        for a, b in (('0', '0'), ('.2', '-.2'), ('.4', '-.4'), ('.4', '-.2'),
                     ('.2', '-.4'), (('.1', '.3'), ('-.25', '-.05')),
                     (('.2', '.4'), '-.15'), ('.17', ('-.32', '-.17')),
                     (('-.1', '.2'), ('-.3', '0')), (('.2', '.6'), ('-.5', '-.1'))):
            options.append(observed(full, a, b))
        split = Step(0, H, Answer(u, F('-.2'), F('.33')), Answer(v, F('.2'), F('.27')))
        options.extend((Pair(split), observed(split, ('.15', '.35'), ('-.18', '-.12'))))
    if len(options) != len(set(options)) or len(options) != 72:
        raise ValueError('generator inventory')
    for i, pair in enumerate(combinations_with_replacement(options, 2)):
        if i % PARTS['history'] != part:
            continue
        for k in (F(0), H/4, H):
            c = readings(i, 2, H)
            model = calibrate(pair, k, H, c)
            oracle = proof.prepare(pair, k, H, c)
            continuum(model, oracle, counts)
            first = oracle.start
            counts['histories'] += 1
            counts['strict'] += first[1]
            counts['repeats'] += pair[0] == pair[1]
            counts['positive'] += 0 < first[0] < 1
            old = proof.graph.prepare(pair, k, True)
            if not proof.graph.equal(model.at(2*H), proof.graph.edge_sets(old, 'separate', H)):
                raise ValueError('unrestricted bands')
            if first == proof.NEVER:
                continue
            counts['possible'] += 1
            back = calibrate(pair[::-1], k, H, c[::-1])
            for e in probes(2*H, (first[0],)):
                if not proof.graph.equal(model.at(e), oracle.bands(e)):
                    raise ValueError('bands', pair, k, e)
                if model.sections(e) != oracle.sections(e) or model.changes(e) != oracle.changes(e):
                    raise ValueError('positions or movements', pair, k, e)
                if not paths.admitted(first, e):
                    continue
                if (back.upper(e)[:2] != model.upper(e)[:2]
                        or events(model.lower(e)) != oracle.lower(e)):
                    raise ValueError('reversal or lower cap', pair, k, e)
                extreme(model, e, counts)
    return counts


def verify(h, k, r, c, t, counts):
    """Check all entries via absolute mark cells, independently of production tiles."""
    checks = compare(h, k, r, c, t)
    oracle = proof.prepare(h, k, r, c)
    counts['histories'] += 1
    for mode, a in checks.items():
        expected = oracle.starts(t, mode)
        first = {}
        for tile, cut in zip(a.tiles, a.cuts, strict=True):
            actual = events(cut)
            if actual != oracle.onset(tile.box, mode):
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
            peak = oracle.peak(e, mode)
            for p in now.pieces:
                if raw.decode(raw.truth(t, p.m, p.p)) != p.masks:
                    raise ValueError('point answer', p)
                value, missed = proof.validate(h, k, r, c, e, p.witness, keep=mode == 'readings')
                if not (value < peak[0] or peak[1] and value == peak[0]):
                    raise ValueError('change cap', p)
                counts['assignments'] += 1
                counts['missed'] += bool(missed)
            if now.union is not None:
                counts['no_joint'] += now.joint is None
                counts['possible'] += 1
    for e in probes(2*r, (s.span.lo for a in checks.values() for s in a.stages)):
        stages = [next(s for s in a.stages if contains(s.span, e)) for a in checks.values()]
        for mode, (x, y) in zip(proof.MODES[1:], pairwise(stages), strict=True):
            if not set(x.tiles) <= set(y.tiles) or bool(x.tiles) != bool(y.tiles):
                raise ValueError('lost history or tile')
            counts['different_'+mode] += x.union != y.union
            counts['new_target_'+mode] += x.union is None and y.union is not None
        if e == 2*r and not all(s.tiles == stages[0].tiles for s in stages):
            raise ValueError('unrestricted histories')
    return checks['readings'], oracle


def cross(part):
    counts = Counter()
    cases = list(scenarios())
    for i, t in enumerate(archived_targets()):
        if i % PARTS['cross'] == part:
            for _, h, k, r, c, _ in cases:
                verify(h, k, r, c, t, counts)
    return counts


def spacings(part):
    counts = Counter()
    targets = archived_targets()
    for i in range(part, 4096, PARTS['spacings']):
        h, k, pin, path, displaced = shifted(i)
        r = max(map(abs, path)) if i % 2 else H
        c = readings(i, len(h), r)
        e = error(c, path)
        a, oracle = verify(h, k, r, c, targets[(i*83+7) % len(targets)], counts)
        model = a.model
        continuum(model, oracle, counts)
        counts['observations'] += len(h)
        counts['omitted'] += c.count(None)
        counts['repeated'] += len(set(h)) < len(h)
        counts['displaced'] += displaced
        counts['equal_cap'] += k == 0
        counts['free_cap'] += k == H
        if not displaced:
            value = check_fit(model, e, model.realize(*pin, e, zeros=path), counts)
            if value != largest(path):
                raise ValueError('given positions changed')
            counts['given'] += 1
            counts['moving'] += bool(value)
        expected = direct(h, k, r, c, *pin)
        known = calibrate(h, k, r, c, edges=pin)
        if not (events(known.first()) == expected == oracle.onset(paths.pin(*pin))):
            raise ValueError('direct interval test', i)
        back = calibrate(h[::-1], k, r, c[::-1])
        if analyze(back, a.target).stages != a.stages:
            raise ValueError('reversal', i)
        cuts = {s.span.lo for s in a.stages} | {e}
        for level in probes(2*r, cuts):
            zones = model.at(level)
            if (not proof.graph.equal(zones, oracle.bands(level))
                    or not proof.graph.equal(zones, back.at(level))):
                raise ValueError('bands', i, level)
            counts['bands'] += 1
        sets = model.sections(e)
        if (sets != oracle.sections(e) or model.changes(e) != oracle.changes(e)
                or (sets[::-1] if sets is not None else None) != back.sections(e)):
            raise ValueError('positions or signed movements', i)
        if events(model.lower(e)) != oracle.lower(e):
            raise ValueError('smallest feasible cap', i)
        if sets is not None:
            extreme(model, e, counts)
        if len(h) >= 4:
            other_h = (h[0], h[2], h[1], *h[3:])
            other_c = (c[0], c[2], c[1], *c[3:])
            other = calibrate(other_h, k, r, other_c)
            counts['permutations'] += 1
            if analyze(other, a.target).stages != a.stages:
                raise ValueError('permuted records must retain their own readings')
            alternate = proof.prepare(other_h, k, r, other_c)
            value = other.upper(e)
            if alternate.peak(e) != (value[:2] if value else None):
                raise ValueError('permuted upper limit')
            counts['different_limit'] += alternate.peak(e) != oracle.peak(e)
    return counts


def marks(part):
    """R433 absolute mark inventory with real endpoint intervals on a separate scale.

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
        c = readings(i, len(h), r)
        e = error(c, path)
        model = calibrate(h, k, r, c)
        if check_fit(model, e, model.realize(m, p, e, zeros=path), counts) != delta:
            raise ValueError('original path')
        counts['missing'] += c.count(None)
        counts['at_reading'] += not e
        expected = raw.truth(t, m, p)
        if expected is None or expected != prior.answer(*setting, ell, eta):
            raise ValueError('original absolute report')
        counts[d] += 1
        counts['at_bound'] += required == k
        counts['moving'] += delta > 0
        counts['exact'] += eta == 0
        counts['observations'] += len(h)
        reached = analyze(model, t).at(e)
        choices = {(m, p): expected}
        for q in reached.pieces:
            proof.validate(h, k, r, c, e, q.witness)
            truth = raw.truth(t, q.m, q.p)
            if raw.decode(truth) != q.masks:
                raise ValueError('tile sample', t, q)
            choices[q.m, q.p] = truth
            counts['tile_witnesses'] += 1
        union = paths.union(choices.values())
        if raw.decode(union) != reached.union:
            raise ValueError('union with original setting', t, m, p)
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
    return counts


def reader(part):
    from tests.ring_lag_readings_reader import reader as inspect

    return inspect(part, PARTS['reader'])


def main():
    if not __debug__:
        raise RuntimeError('the profile proof requires assertions')
    jobs = {}
    for fn in (lattice, ranks, history, cross, spacings, marks, reader):
        for part in range(PARTS[fn.__name__]):
            jobs[fn.__name__+str(part)] = lambda f=fn, i=part: f(i)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('part', choices=jobs)
    print(dict(jobs[parser.parse_args().part]()))


if __name__ == '__main__':
    main()
