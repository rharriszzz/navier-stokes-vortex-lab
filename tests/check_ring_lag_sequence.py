"""R435 extended checks. Run one named part at a time in a bounded process."""
import argparse
from collections import Counter
from fractions import Fraction as F
from itertools import combinations_with_replacement, pairwise, product

from physics_first.ring_lag_report import contains
from physics_first.ring_lag_sequence import calibrate
from physics_first.ring_lag_sequence_audit import analyze, compare
from physics_first.ring_lag_sequence_cases import scenarios
from physics_first.ring_lag_steps import Answer, Step
from physics_first.ring_lag_steps_cases import exact
from physics_first.ring_lag_zero import H, Pair
from physics_first.ring_lag_zero_audit import Target
from physics_first.ring_lag_zero_cases import directions, observed
from tests import ring_lag_sequence_oracle as proof
from tests.check_ring_lag_mismatch import make, unequal_steps
from tests.check_ring_lag_steps import archived_targets
from tests.check_ring_lag_zero import spaced
from tests.test_ring_lag_sequence_archive import direct

raw, paths = proof.raw, proof.paths
N, U, P = raw.DIRECTIONS
PARTS = dict(lattice=3, ranks=8, cross=6, spacings=6, marks=24, reader=4)
ORIGIN = observed(exact(0, U, U), 0, 0)


def witness(model, d, m, p, *, zeros=None):
    w = model.realize(m, p, d, zeros=zeros)
    proof.validate(model.pairs, model.kappa, model.rho, d, m, p, w.steps)
    return w


def lattice(part):
    """Enumerate all ordered triples of twelve exact records per fixed band.

    The raw positions, edges and cap are multiples of .1. Therefore every
    single-pair interval end is a multiple of .05. With three checks each
    cut is a multiple of .025. Test the intervening .0125 cells too. On
    each such probe the reachable ends remain multiples of .0125. A .00625
    grid also represents every open gap. One tick here is .00625 µm.
    """
    counts = Counter()
    r = H/2
    ticks = range(-32, 33)

    def sign(t, m, p):
        if t == 64:
            t = -64
        return N if t < -m else P if t > p else U

    def observation(a, b, u, v):
        step = directions(u, v)
        zset = []
        for z in ticks:
            x, y = a-z, z-b
            if (0 <= x <= 64 and 0 <= y <= 64 and abs(x-y) <= k
                    and sign(x, m, p) == u and sign(-y, m, p) == v):
                zset.append(z)
        counts['positions'] += len(ticks)
        counts['allowed'] += len(zset)
        return observed(step, F(a, 160), F(b, 160)), tuple(zset)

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
        distances = {vals: {z: min(abs(w-z) for w in vals) for z in ticks}
                     for _, vals in data if vals}
        first = {}
        for i, j, l in product(range(len(data)), repeat=3):
            h, sets = zip(data[i], data[j], data[l], strict=True)
            value = proof.NEVER
            if all(sets):
                a, b, c = sets
                cost = min(max(distances[a][q], distances[c][q]) for q in b)
                probe = (cost+1)//2*2
                value = (F(probe//4, 40), bool(probe % 4))
                counts['feasible'] += 1
                counts['strict'] += value[1]
                counts['positive'] += value[0] > 0
            model = calibrate(h, F(k, 160), r, edges=edges)
            cut, = analyze(model).cuts
            if proof.events(cut) != value:
                raise ValueError('lattice change', h, k, edges, cut, value)
            first[i, j, l] = value
            counts['histories'] += 1
            if cut:
                witness(model, F(probe, 160), *edges)
                counts['witnesses'] += 1
        for (i, j, l), value in first.items():
            if first[l, j, i] != value:
                raise ValueError('reversed history')
            counts['reordered'] += first[i, l, j] != value
    return counts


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
                # The exact zero pair pins just one endpoint of the walk.
                # The transition to it is an R434 radius test at the other check.
                model = calibrate(history, k, H)
                old = proof.graph.prepare((obs,), k)
                spans = proof.graph.ranges(old)
                expected = proof.graph.onset(old)
                analysis = analyze(model)
                if proof.events(analysis.cuts[0]) != expected:
                    raise ValueError('movement to anchor', history, k)
                counts['histories'] += 1
                counts['feasible'] += bool(spans)
                counts['disconnected'] += len(spans) > 1
                counts['points'] += sum(a == b for a, b, _, _ in spans)
                counts['strict'] += expected[1]
                if spans:
                    index = i % 2
                    if model.sections(2*H)[index] != spans:
                        raise ValueError('anchor position set', history, k)
                    d = (expected[0]+H)/2 if expected[1] else expected[0]
                    here = analysis.at(d)
                    if not proof.graph.equal(here.bands, proof.graph.edge_sets(old, 'shared', d)):
                        raise ValueError('anchor band', history, k)
                    fit, = here.pieces
                    proof.validate(history, k, H, d, fit.m, fit.p, fit.witness.steps)
                    counts['witnesses'] += 1
    return counts


def history():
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
    for pair in combinations_with_replacement(options, 2):
        for k in (F(0), H/4, H):
            model = calibrate(pair, k, H)
            check = analyze(model)
            first = proof.events(check.cuts[0])
            parts = proof.prepare(pair, k, H)
            if proof.onset(parts) != first:
                raise ValueError('history change', pair, k)
            if check.stages != analyze(calibrate(pair[::-1], k, H)).stages:
                raise ValueError('reversal', pair, k)
            counts['histories'] += 1
            counts['strict'] += first[1]
            counts['repeats'] += pair[0] == pair[1]
            counts['rescued'] += proof.ALWAYS < first < proof.NEVER
            counts['positive'] += 0 < first[0] <= 2*H
            for mode, d in (('shared', F(0)), ('separate', 2*H)):
                old = proof.graph.prepare(pair, k, mode == 'separate')
                if not proof.graph.equal(model.at(d), proof.graph.edge_sets(old, mode, H)):
                    raise ValueError('history endpoint', pair, k)
                counts[mode] += paths.admitted(first, d)
            if first != proof.NEVER:
                for d in proof.probes(2*H, (first[0],)):
                    here = check.at(d)
                    if not proof.graph.equal(here.bands, proof.edge_sets(parts, 'ordered', d)):
                        raise ValueError('history bands', pair, k, d)
                    if model.sections(d) != proof.sections(parts, 2, d):
                        raise ValueError('history positions', pair, k, d)
                    for x in here.pieces:
                        proof.validate(pair, k, H, d, x.m, x.p, x.witness.steps)
                        counts['witnesses'] += 1
    if (counts['histories'], counts['shared'], counts['separate'], counts['rescued']) != (
            7884, 2666, 3416, 750):
        raise ValueError('R434 inventory')
    return counts


def verify(history, k, r, t, counts):
    """All absolute mark cells, every entry and a point between each two."""
    checks = compare(history, k, r, t)
    parts = proof.prepare(history, k, r)
    counts['histories'] += 1
    for mode, a in checks.items():
        expected = proof.starts(parts, t, mode)
        first = {}
        for tile, cut in zip(a.tiles, a.cuts, strict=True):
            actual = proof.events(cut)
            if actual != proof.onset(parts, tile.box, mode):
                raise ValueError('tile threshold', history, k, r, t, mode, tile, cut)
            if cut:
                first[tile.masks] = min(actual, first.get(tile.masks, proof.NEVER))
                counts['strict'] += not cut.attained
                counts['positive'] += cut.radius > 0
            counts['tiles'] += 1
        if first != {raw.decode(bits): start for bits, start in expected.items()}:
            raise ValueError('absolute thresholds', history, k, r, t, mode)
        counts['stages'] += len(a.stages)
        for d in proof.probes(2*r, (s.span.lo for s in a.stages)):
            possible = paths.possible(expected, d)
            now = a.at(d)
            counts['cells'] += 1
            if (now.union != raw.decode(paths.union(possible))
                    or {p.masks for p in now.pieces} != {raw.decode(b) for b in possible}):
                raise ValueError('absolute decisions', history, k, r, t, mode, d)
            for p in now.pieces:
                if raw.decode(raw.truth(t, p.m, p.p)) != p.masks:
                    raise ValueError('point answer', p)
                if p.witness:
                    proof.validate(history, k, r, d, p.m, p.p, p.witness.steps)
                    counts['assignments'] += 1
            if now.union is not None:
                if now.joint is None:
                    if t.direction != U or mode != 'ordered' or not r:
                        raise ValueError('lost guaranteed joint attainment')
                    counts['no_joint'] += 1
                counts['possible'] += 1

    for d in proof.probes(2*r, (s.span.lo for a in checks.values() for s in a.stages)):
        actual, tight, closed = (next(s for s in a.stages if contains(s.span, d))
                                 for a in checks.values())
        if (actual.union is None) != (tight.union is None):
            raise ValueError('tight intervals changed feasibility')
        if (t.direction != U and not actual.union == tight.union == closed.union
                or not r and actual.union != tight.union):
            raise ValueError('lost a one-edge or exact-zero guarantee')
        counts['different_tight'] += actual.union != tight.union
        counts['different_closed'] += closed.union != tight.union
    a = checks['ordered']
    counts['tile_change'] += len(a.stages) > 1
    counts['union_change'] += a.stages[0].union != a.stages[-1].union
    return a, parts


def cross(part):
    counts = Counter()
    cases = list(scenarios())
    for i, t in enumerate(archived_targets()):
        if i % PARTS['cross'] == part:
            for _, h, k, r, _ in cases:
                verify(h, k, r, t, counts)
    return counts


def shifted(i):
    """Move both raw endpoints of a pair by the same amount, preserving its steps."""
    history, k, pin, z, displaced = spaced(i)
    data, path = [], []
    for j, obs in enumerate(history):
        point = z if not j or i % 7 == 0 else H*((i*13+j*7+i*j) % 39-19)/19
        shift = point-z
        path.append(point)
        data.append(Pair(obs.step, tuple(t+shift for t in obs.plus), tuple(t+shift for t in obs.minus)))
    return tuple(data), k, pin, tuple(path), displaced


def largest(path):
    return max((abs(a-b) for a, b in pairwise(path)), default=F(0))


def spacings(part):
    counts = Counter()
    targets = archived_targets()
    for i in range(part, 4096, PARTS['spacings']):
        h, k, pin, path, displaced = shifted(i)
        r = max(map(abs, path)) if i % 2 else H
        d = largest(path)
        a, parts = verify(h, k, r, targets[(i*83+7) % len(targets)], counts)
        model = a.model
        counts['observations'] += len(h)
        counts['repeated'] += len(set(h)) < len(h)
        counts['displaced'] += displaced
        counts['equal_cap'] += k == 0
        counts['free_cap'] += k == H
        if not displaced:
            witness(model, d, *pin, zeros=path)
            counts['given'] += 1
            counts['moving'] += bool(d)
        expected = direct(h, k, r, *pin)
        known = calibrate(h, k, r, edges=pin)
        if not (proof.events(analyze(known).cuts[0]) == expected == proof.onset(parts, paths.pin(*pin))):
            raise ValueError('direct interval test', i)
        back = calibrate(h[::-1], k, r)
        if analyze(back, a.target).stages != a.stages:
            raise ValueError('reversal', i)
        cuts = {s.span.lo for s in a.stages} | {d}
        for delta in proof.probes(2*r, cuts):
            zones = model.at(delta)
            if (not proof.graph.equal(zones, proof.edge_sets(parts, 'ordered', delta))
                    or not proof.graph.equal(zones, back.at(delta))):
                raise ValueError('bands', i, delta)
            counts['bands'] += 1
        sets = model.sections(d)
        if (sets != proof.sections(parts, len(h), d)
                or (sets[::-1] if sets is not None else None) != back.sections(d)):
            raise ValueError('positions', i)
        if len(h) >= 4:
            swapped = (h[0], h[2], h[1], *h[3:])
            other = calibrate(swapped, k, r)
            check = analyze(other, a.target)
            counts['permutations'] += 1
            counts['different_order'] += a.stages != check.stages
            if proof.onset(proof.prepare(swapped, k, r)) != proof.events(analyze(other).cuts[0]):
                raise ValueError('permuted history', i)
            if not all(proof.graph.equal(model.at(change), other.at(change)) for change in (0, 2*r)):
                raise ValueError('permuted limiting cases', i)
    return counts


def marked_history(i, m, p):
    steps, k, required = unequal_steps(i, m, p)
    path, checks = [], []
    for j, s in enumerate(steps):
        z = H*((i+j*(i//17)) % 17-8)/8
        path.append(z)
        x, y = abs(s.forward.ell), abs(s.backward.ell)
        pad = (F(0), H/10, H/3, F(1, 10**18))[(i+j) % 4]
        q = (H/4, F(0), H/15)[(i+j) % 3]
        checks.append(Pair(s, (z+x-pad, z+x+q), (z-y-q, z-y+pad)))
    return tuple(checks), k, required, tuple(path)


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
        model = calibrate(h, k, r)
        witness(model, delta, m, p, zeros=path)
        expected = raw.truth(t, m, p)
        if expected is None or expected != prior.answer(*setting, ell, eta):
            raise ValueError('original absolute report')
        counts[d] += 1
        counts['at_bound'] += required == k
        counts['moving'] += delta > 0
        counts['exact'] += eta == 0
        counts['observations'] += len(h)
        reached = analyze(model, t).at(delta)
        choices = {(m, p): expected}
        for q in reached.pieces:
            proof.validate(h, k, r, delta, q.m, q.p, q.witness.steps)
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
    from tests.ring_lag_sequence_reader import reader as inspect

    return inspect(part, PARTS['reader'])


def main():
    jobs = {'history': history}
    for fn in (lattice, ranks, cross, spacings, marks, reader):
        for part in range(PARTS[fn.__name__]):
            jobs[fn.__name__+str(part)] = lambda f=fn, i=part: f(i)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('part', choices=jobs)
    print(dict(jobs[parser.parse_args().part]()))


if __name__ == '__main__':
    main()
