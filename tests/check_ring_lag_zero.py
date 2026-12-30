"""R434 extended checks. Each named part runs in its own bounded process."""
import argparse
from collections import Counter
from fractions import Fraction as F
from itertools import combinations_with_replacement, pairwise, product

from physics_first.ring_lag_report import contains
from physics_first.ring_lag_steps import Answer, Step
from physics_first.ring_lag_zero import H, Pair, calibrate
from physics_first.ring_lag_zero_audit import Target, analyze, compare
from physics_first.ring_lag_zero_cases import directions, observed, scenarios
from tests import ring_lag_zero_oracle as proof
from tests.check_ring_lag_mismatch import make, unequal_steps
from tests.check_ring_lag_steps import archived_targets
from tests.test_ring_lag_zero import check_regions

raw, old = proof.raw, proof.old
N, U, P = raw.DIRECTIONS
PARTS = dict(ranks=5, cross=5, spacings=3, marks=16)


def endpoints():
    """Brute force on the 0.2 µm lattice, including all closed raw intervals.

    With fixed lattice edges and positions, changes in z are at multiples
    of a half tick. Test them and all quarter ticks. For fixed such z the
    step bounds are multiples of a quarter tick. A gap midpoint suffices
    even for strict comparisons, hence the eighth-tick step grid.
    """
    counts = Counter()
    vals = (0, 8, 16)
    positions = range(-16, 17, 2)
    edge_points = tuple(product(vals, repeat=2))
    bits = {}
    for x, y in product(range(17), repeat=2):
        mask = 0
        for i, (m, p) in enumerate(edge_points):
            signed = -16 if x == 16 else x
            d = (signed > p)-(signed < -m)+1
            e = 0 if y > m else 1
            mask |= 1 << (9*(3*d+e)+i)
        bits[x, y] = mask
    plus = list(combinations_with_replacement(range(-16, 33, 8), 2))
    minus = list(combinations_with_replacement(range(-32, 17, 8), 2))
    for (a, b), (c, d), k in product(plus, minus, vals):
        truth = {}
        for z in positions:
            answer = 0
            for x in range(max(0, a-z), min(16, b-z)+1):
                for y in range(max(0, z-d, x-k), min(16, z-c, x+k)+1):
                    answer |= bits[x, y]
                    counts['step_pairs'] += 1
            truth[z] = answer
        for j, (u, v) in enumerate(raw.PAIRS):
            h = (observed(directions(u, v), (F(a, 40), F(b, 40)), (F(c, 40), F(d, 40))),)
            model = calibrate(h, F(k, 40))
            counts['histories'] += 1
            for i, (m, p) in enumerate(edge_points):
                edge = F(m, 40), F(p, 40)
                spans = model.zeros(*edge)
                if any((x*10).denominator != 1 for s in spans for x in s[:2]):
                    raise ValueError('unexpected zero endpoint', spans)
                counts['sections'] += 1
                flag = 1 << (9*j+i)
                for z in positions:
                    pos = F(z, 40)
                    hit = any(contains(t, pos) for t in spans)
                    if hit != bool(truth[z] & flag):
                        raise ValueError('raw enumeration', edge, h, k, z)
                    counts['decisions'] += 1
                    counts['feasible'] += hit
                if spans:
                    z = old.mid(spans[0])
                    witness = model.realize(*edge, abs(z), zero=z)
                    proof.validate(h, F(k, 40), abs(z), witness, False)
                    counts['witnesses'] += 1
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
            history = (Pair(make(n, fields, u, v), plus, minus),)
            counts['directions'] += 1
            for k in (F(0), H/3, H):
                check_regions(history, k)
                model = calibrate(history, k)
                spans = model.ranges()
                counts['histories'] += 1
                counts['feasible'] += bool(spans)
                counts['disconnected'] += len(spans) > 1
                counts['points'] += sum(a == b for a, b, _, _ in spans)
                counts['open'] += sum(not (l and r) for _, _, l, r in spans)
                if spans:
                    if model.ranges() != proof.ranges(proof.prepare(history, k)):
                        raise ValueError('raw position set', history, k)
                    item = analyze(model).at(H).pieces[0]
                    proof.validate(history, k, H, item.witness, False)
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
            check_regions(pair, k)
            counts['histories'] += 1
            onsets = []
            for separate in (False, True):
                model = calibrate(pair, k, separate=separate)
                expected = proof.onset(proof.prepare(pair, k, separate))
                if expected != proof.NEVER:
                    counts['separate' if separate else 'shared'] += 1
                    r = (expected[0]+H)/2 if expected[1] else expected[0]
                    item = analyze(model).at(r).pieces[0]
                    proof.validate(pair, k, r, item.witness, separate)
                    counts['different_zeros'] += item.witness.steps[0].z != item.witness.steps[1].z
                onsets.append(expected)
            joint, apart = onsets
            if apart > joint:
                raise ValueError('dropped history', pair, k)
            counts['earlier'] += apart < joint
            counts['rescued'] += apart < joint == proof.NEVER
            counts['strict'] += joint[1]
            counts['repeats'] += pair[0] == pair[1]
    return counts


def verify(history, k, t, counts):
    """Every threshold from the entire raw graph on the absolute target cells."""
    checks = compare(history, k, t)
    counts['histories'] += 1
    for mode, a in checks.items():
        separate = mode == 'separate'
        parts = proof.prepare(history, k, separate)
        expected = proof.starts(parts, t, mode)
        first = {}
        for tile, cut in zip(a.tiles, a.cuts, strict=True):
            actual = (cut.radius, not cut.attained) if cut else proof.NEVER
            if actual != proof.onset(parts, tile.box, mode):
                raise ValueError('tile threshold', history, k, t, mode, tile, cut)
            if cut:
                first[tile.masks] = min(actual, first.get(tile.masks, proof.NEVER))
                counts['strict'] += not cut.attained
                counts['positive'] += cut.radius > 0
            counts['tiles'] += 1
        if first != {raw.decode(bits): start for bits, start in expected.items()}:
            raise ValueError('absolute thresholds', history, k, t, mode)
        counts['stages'] += len(a.stages)
        levels = {F(0), H} | {s.span.lo for s in a.stages}
        for cell in old.axis(levels):
            rho = old.mid(cell)
            possible = old.possible(expected, rho)
            now = a.at(rho)
            counts['cells'] += 1
            if now.union != raw.decode(old.union(possible)):
                raise ValueError('absolute union', history, k, t, mode, rho)
            for p in now.pieces:
                if raw.decode(raw.truth(t, p.m, p.p)) != p.masks:
                    raise ValueError('point answer', p)
                if p.witness:
                    proof.validate(history, k, rho, p.witness, separate)
                    counts['assignments'] += 1
            if now.union is not None:
                if now.joint is None:
                    if t.direction != U or mode in ('tight', 'closed') or not rho:
                        raise ValueError('lost guaranteed joint attainment')
                    counts['no_joint_'+mode] += 1
                counts['possible'] += 1

    levels = {F(0), H} | {s.span.lo for a in checks.values() for s in a.stages}
    for cell in old.axis(levels):
        rho = old.mid(cell)
        actual, relaxed, tight, closed = (next(s for s in a.stages if contains(s.span, rho))
                                          for a in checks.values())
        if (actual.union is None) != (tight.union is None):
            raise ValueError('tight intervals changed feasibility')
        if (t.direction != U and not actual.union == tight.union == closed.union
                or rho == 0 and not actual.union == tight.union == relaxed.union):
            raise ValueError('lost a one-edge or exact-zero guarantee')
        counts['different_separate'] += actual.union != relaxed.union
        counts['different_tight'] += actual.union != tight.union
        counts['different_closed'] += closed.union != tight.union


def cross(part):
    counts = Counter()
    for i, t in enumerate(archived_targets()):
        if i % PARTS['cross'] == part:
            for _, h, k, _ in scenarios():
                verify(h, k, t, counts)
    return counts


def spaced(i):
    """Deterministic unequal spacings, exact contacts, repeats and displaced endpoints."""
    def value(j, n=37):
        return H*((i*(17+j)+23*j*j+3) % (n+1))/n

    m, p = value(1), value(2, 41)
    z = 2*value(3, 31)-H
    data = []
    bound = F(0)
    for j in range(1+i % 5):
        u, v = value(4+j, 43), value(10+j, 47)
        if (i+j) % 3 == 0:
            u = (p, H, F(0))[(i//3+j) % 3]
        if (i+j) % 5 == 0:
            v = (m, H, u)[(i//5+j) % 3]
        if i % 7 == 0:
            v = u
        bound = max(bound, abs(u-v))
        r, s = value(15+j, 17), value(21+j, 13)
        a = Answer(raw.direction(u, m, p), -H if u == H else u, r)
        b = Answer(raw.direction(-v, m, p), -v, s)
        step = Step(max(0, min(u, v)-s/3), min(H, max(u, v)+r/3), a, b)
        pad = (F(0), r/2, s/3, F(1, 10**18))[(i+j) % 4]
        plus, minus = (z+u-pad, z+u+s/3), (z-v-r/5, z-v+pad)
        data.append(Pair(step, plus, minus))
    displaced = i % 11 == 0
    if displaced:
        last = data[-1]
        data.append(Pair(last.step, (last.plus[1]+H, last.plus[1]+2*H), last.minus))
    elif i % 13 == 0:
        data.append(data[0])
    cap = (bound, H, (bound+H)/2)[i % 3]
    return tuple(data), cap, (m, p), z, displaced


def spacings(part):
    counts = Counter()
    targets = archived_targets()
    for i in range(part, 4096, PARTS['spacings']):
        h, k, pin, z, changed = spaced(i)
        check_regions(h, k)
        counts['observations'] += len(h)
        counts['repeated'] += len(set(h)) < len(h)
        counts['displaced'] += changed
        counts['equal_cap'] += k == 0
        counts['free_cap'] += k == H
        if not changed:
            w = calibrate(h, k).realize(*pin, abs(z), zero=z)
            proof.validate(h, k, abs(z), w, False)
            counts['given'] += 1
        if i % 8 == 0:
            check_regions(h, k, pin)
            counts['pinned'] += 1
        verify(h, k, targets[(i*83+7) % len(targets)], counts)
    return counts


def marked_history(i, m, p):
    steps, k, required = unequal_steps(i, m, p)
    z = H*(i % 17-8)/8
    checks = []
    for j, s in enumerate(steps):
        x, y = abs(s.forward.ell), abs(s.backward.ell)
        pad = (F(0), H/10, H/3, F(1, 10**18))[(i+j) % 4]
        q = (H/4, F(0), H/15)[(i+j) % 3]
        checks.append(Pair(s, (z+x-pad, z+x+q), (z-y-q, z-y+pad)))
    return tuple(checks), k, required, z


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
        h, k, required, z = marked_history(i, m, p)
        model = calibrate(h, k)
        witness = model.realize(m, p, abs(z), zero=z)
        proof.validate(h, k, abs(z), witness, False)
        expected = raw.truth(t, m, p)
        if expected is None or expected != prior.answer(*setting, ell, eta):
            raise ValueError('original absolute report')
        counts[d] += 1
        counts['at_bound'] += required == k
        counts['nonzero'] += z != 0
        counts['exact'] += eta == 0
        counts['observations'] += len(h)
        reached = analyze(model, t).at(abs(z))
        choices = {(m, p): expected}
        for q in reached.pieces:
            proof.validate(h, k, abs(z), q.witness, False)
            truth = raw.truth(t, q.m, q.p)
            if raw.decode(truth) != q.masks:
                raise ValueError('tile sample', t, q)
            choices[q.m, q.p] = truth
            counts['tile_witnesses'] += 1
        union = old.union(choices.values())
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


def main():
    jobs = {'endpoints': endpoints, 'history': history}
    for name, fn in [('ranks', ranks), ('cross', cross), ('spacings', spacings), ('marks', marks)]:
        for part in range(PARTS[name]):
            jobs[name+str(part)] = lambda f=fn, i=part: f(i)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('part', choices=(*jobs, 'reader'))
    name = parser.parse_args().part
    if name == 'reader':
        from tests.ring_lag_zero_reader import reader
        print(dict(reader()))
    else:
        print(dict(jobs[name]()))


if __name__ == '__main__':
    main()
