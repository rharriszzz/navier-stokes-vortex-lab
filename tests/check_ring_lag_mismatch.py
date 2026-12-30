"""R433 extended checks. Invoke one named part per bounded process."""
import argparse
from collections import Counter
from fractions import Fraction as F
from functools import cache, partial
from itertools import combinations_with_replacement, product

from physics_first.ring_lag_mismatch import H, band, bounds, calibrate, realize
from physics_first.ring_lag_mismatch_audit import Target, evaluate, sweep
from physics_first.ring_lag_steps import Answer, Step
from tests import ring_lag_mismatch_grid as grid
from tests import ring_lag_mismatch_oracle as proof
from tests.check_ring_lag_steps import all_intervals, archived_targets

raw = proof.raw


def make(n, fields, u, v):
    a, b, c, r, d, t = (F(x, 20*n) for x in fields)
    return Step(a, b, Answer(u, c, r), Answer(v, d, t))


def check_assignment(steps, m, p, k):
    proof.validate(steps, m, p, k, realize(steps, m, p, k))


def ranks():
    """Every weak order of six endpoints on its regular representative grid."""
    counts = Counter()
    for n, fields in raw.rank_cases():
        masks = grid.table(n, fields)
        counts['windows'] += 1
        for i, (u, v) in enumerate(raw.PAIRS):
            step = make(n, fields, u, v)
            counts['directions'] += 1
            expected = proof.onset((step,))
            counts['strict'] += expected[1]
            counts['positive'] += 0 < expected[0] <= H
            before = 0
            for j, table in enumerate(masks):
                k, bits = H*j/n, table[i]
                regions = calibrate((step,), k)
                if grid.union(n, k, regions) != bits or before & ~bits:
                    raise ValueError('edge grid', step, k, regions)
                if bool(bits) != proof.admitted(expected, k):
                    raise ValueError('onset', step, k, expected)
                counts['calibrations'] += 1
                counts['decisions'] += len(grid.lattice(n))
                counts['admitted'] += bits.bit_count()
                counts['expanded'] += j > 0 and bits != before
                before = bits
                for z in regions:
                    check_assignment((step,), *z.point(), k)
                    counts['assignments'] += 1
                    counts['diagonal'] += z.mp or z.pm
    print(dict(counts))


def algebra():
    """Every endpoint inclusion and both cuts, then all meets on three levels."""
    counts = Counter()
    for n in (2, 5):
        options = list(all_intervals(n))
        for j in range(n+1):
            k = H*j/n
            checks = {}
            for x, y in product(options, repeat=2):
                for mp, pm in product((False, True), repeat=2):
                    z = x, y, k, mp, pm
                    bits = grid.bitmap(n, z)
                    actual = band(*z)
                    if not bits:
                        if actual:
                            raise ValueError('expected empty', z, actual)
                        counts['empty'] += 1
                        continue
                    if actual is None or grid.bitmap(n, actual) != bits:
                        raise ValueError('changed region', z, actual)
                    if actual[:2] != grid.projections(n, bits):
                        raise ValueError('incorrect projection', z, actual)
                    if not proof.includes(z, *actual.point()):
                        raise ValueError('missing point', z, actual)
                    counts['nonempty'] += 1
                    counts['two_active'] += actual.mp and actual.pm
                    checks[actual] = bits
            if n == 2:
                for x, y in product(checks, repeat=2):
                    q = x.meet(y)
                    if (checks.get(q) if q else 0) != checks[x] & checks[y]:
                        raise ValueError('meet', x, y, q)
                    counts['meets'] += 1
    print(dict(counts))


@cache
def generators(n):
    """Keep one real input for each one-step relation and bound."""
    result = [{} for j in range(n+1)]
    for _, fields in raw.rank_cases(grid=n):
        for masks, found in zip(grid.table(n, fields), result, strict=True):
            for (u, v), bits in zip(raw.PAIRS, masks, strict=True):
                if bits not in found:
                    found[bits] = make(n, fields, u, v)
    return result


@cache
def histories(n, j):
    """Closure under intersections. One shortest history for each relation."""
    full = (1 << len(grid.lattice(n)))-1
    result = {full: ()}
    work = [full]
    seeds = generators(n)[j]
    for before in work:
        for bits, step in seeds.items():
            after = before & bits
            if after not in result:
                result[after] = (*result[before], step)
                work.append(after)
    return result


def history():
    n = 4
    counts = Counter()
    for j in range(n+1):
        k = H*j/n
        seeds = generators(n)[j]
        items = histories(n, j)
        counts[f'generators_{j}'] = len(seeds)
        counts[f'lists_{j}'] = len(items)
        counts['transitions'] += len(seeds)*len(items)
        for bits, steps in items.items():
            counts['lists'] += 1
            counts['length_'+str(len(steps))] += 1
            zones = calibrate(steps, k)
            for result in (zones, calibrate(reversed(steps), k), calibrate(steps+steps, k)):
                if grid.union(n, k, result) != bits:
                    raise ValueError('history', steps, k, bits, result)
            if not bits:
                if bounds(zones) or bounds(zones, close=True):
                    raise ValueError('empty history gained bounds')
                continue
            for z in zones:
                check_assignment(steps, *z.point(), k)
                counts['assignments'] += 1
                counts['two_active'] += z.mp and z.pm
            actual = {pt for i, pt in enumerate(grid.lattice(n)) if bits & (1 << i)}
            for (m, p), (a, b) in combinations_with_replacement(actual, 2):
                if (max(m, a), max(p, b)) not in actual:
                    raise ValueError('maximum', steps, k)
                counts['joins'] += 1
            hull, = bounds(zones)
            if hull[:2] != grid.projections(n, bits):
                raise ValueError('marginal endpoints')
            counts['strict_relaxations'] += grid.bitmap(n, hull) != bits
            counts['omitted_edges'] += len(grid.lattice(n))-bits.bit_count()
    print(dict(counts))


def check_grid(refined, result, bits):
    """Compare every contact and open cell, including infeasible targets."""
    active = refined.lift(bits)
    possible = {value for value, points in refined.answers.items() if points & active}
    answer = proof.union(possible)
    seen = 0
    for z, tile, masks in result.pieces:
        area = refined.bitmap(z)
        if seen & area or area & ~refined.areas[masks]:
            raise ValueError('wrong piece', z, tile, masks)
        seen |= area
    if active != seen or result.union != raw.decode(answer):
        raise ValueError('different coverage or orders', result)
    if (result.joint is None) != (answer is None):
        raise ValueError('lost joint assignment')
    return active, answer


def grids(part):
    """Every attainable five-level history against all 231 absolute grids."""
    n = 4
    counts = Counter()
    for j in range(n+1):
        k = H*j/n
        cases = [(bits, steps, calibrate(steps, k)) for bits, steps in histories(n, j).items()]
        for i, target in enumerate(archived_targets()):
            if i % PARTS['grids'] != part:
                continue
            refined = grid.Refined(n, k, target)
            counts['grids'] += 1
            for bits, steps, zones in cases:
                actual = evaluate(zones, target)
                area, wanted = check_grid(refined, actual, bits)
                counts['histories'] += 1
                counts['probes'] += len(refined.points)
                counts['inside'] += area.bit_count()
                counts['pieces'] += len(actual.pieces)
                counts['feasible_pieces'] += sum(x.masks is not None for x in actual.pieces)
                if wanted is not None:
                    m, p = actual.joint
                    check_assignment(steps, m, p, k)
                    if raw.truth(target, m, p) != wanted:
                        raise ValueError('one band', actual)
                    counts['joint'] += 1
                    counts['matched_bits'] += wanted.bit_count()
                tight = evaluate(bounds(zones), target)
                closed = evaluate(bounds(zones, close=True), target)
                if tight.union != actual.union:
                    raise ValueError('tight union')
                counts['extra_answers'] += bool({x.masks for x in tight.pieces}
                                                - {x.masks for x in actual.pieces})
                counts['changed_when_closed'] += closed.union != actual.union
                counts['rescued_by_closure'] += closed.joint is not None and actual.joint is None
    print(dict(counts))


def unequal_steps(i, m, p):
    """Give one feasible history, without revealing its edges to the solver."""
    h = H
    mid = (m+p)/2 if m != p else (m+h)/2
    x = (mid+h)/2
    y = mid/2
    # Keep the half step alone on alternating sides and include an equality.
    pairs = [(h, x), (p, m), (y, mid)] if i % 2 else [(x, h), (p, m), (mid, y)]
    bound = max(abs(a-b) for a, b in pairs)
    k = (bound+h)/2 if i % 3 == 0 else bound

    def obs(t, e):
        return Answer(raw.direction(t, m, p), -h if t == h else t, e)

    def step(a, b, r):
        return Step(max(F(0), min(a, b)-r), min(h, max(a, b)+r), obs(a, r), obs(-b, r/2))

    steps = tuple(step(a, b, r) for (a, b), r in zip(pairs, (F(0), h/10, h/5), strict=True))
    proof.validate(steps, m, p, k, pairs)
    return steps, k, bound
def marks(part):
    """Construct real x, s, u, v and re-read absolute marks in both orders."""
    from physics_first.ring_lag_edges import possible
    from tests import ring_lag_edges_cycles as previous
    from tests.check_ring_lag_plan import read_marks
    from tests.test_ring_hidden_archive import geometry

    counts = Counter()
    for i, setting in enumerate(previous.parameters()):
        if i % PARTS['marks'] != part:
            continue
        a, b, v, m, p, d = setting
        unit, atoms = previous.cells(*setting)
        # Include all offsets, a singleton, the wrap, or a directed subarc.
        n = len(atoms)
        j = (i//4) % n
        if i % 4 == 0:
            ell, eta = F(0), H
        elif i % 4 == 1:
            ell, eta = previous.previous.arc(unit, atoms, j, j)
        else:
            start, end = (n-1, 0) if i % 4 == 2 else (j, (j+n//2) % n)
            ell, eta = previous.previous.arc(unit, atoms, start, end)
        target = Target(a, b, v, d, ell, eta)
        steps, k, required = unequal_steps(i, m, p)
        zones = calibrate(steps, k)
        if sum(proof.includes(z, m, p) for z in zones) != 1:
            raise ValueError('known edge excluded')
        result = evaluate(zones, target)
        old = raw.truth(target, m, p)
        if old is None or old != previous.answer(*setting, ell, eta):
            raise ValueError('original report', target, m, p)
        x, y = result.joint
        check_assignment(steps, x, y, k)
        answer = raw.truth(target, x, y)
        if answer is None or old & ~answer or raw.decode(answer) != result.union:
            raise ValueError('profile', target, result)
        if evaluate(bounds(zones), target).union != result.union:
            raise ValueError('independent limits', result)
        counts[d] += 1
        counts['at_bound'] += required == k
        counts['nonzero'] += required > 0
        counts['changed'] += old != answer
        counts['exact'] += eta == 0
        counts['steps'] += len(steps)
        for bit, (key, number) in enumerate(raw.graph.OPTIONS):
            item = possible(geometry()[number], *target.at(x, y), key)
            if bool(item) != bool(answer & (1 << bit)):
                raise ValueError('missing decision', target, number, key)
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
    print(dict(counts))


def verify_walks(steps, target, counts):
    """Compare each threshold and its flag with the unprojected graph.

    Check also every resulting singleton and open gap, against absolute
    mark cells that have no dependence on the production target tiles.
    """
    tiles = target.tiles()
    first = proof.starts(steps, target)
    stages = sweep(steps, target)
    starts = {}
    for s in stages:
        for index in s.tiles:
            starts.setdefault(index, (s.span.lo, not s.span.left))
    counts['histories'] += 1
    counts['stages'] += len(stages)
    counts['changed'] += len(stages) > 1
    counts['unattained'] += sum(strict for val, strict in first.values())
    counts['positive'] += sum(val > 0 for val, strict in first.values())
    for i, tile in enumerate(tiles, 1):
        when = proof.onset(steps, tile.box)
        if starts.get(i, proof.NEVER) != when:
            raise ValueError('first tile contact', steps, i, when, stages)
        counts['tiles'] += 1
    endpoints = {F(0), H} | {v for v, s in first.values()} | {s.span.lo for s in stages}
    for segment in proof.axis(endpoints):
        k = proof.mid(segment)
        row, = [s for s in stages if raw.inside(s.span, k)]
        expected = proof.possible(first, k)
        result = evaluate(calibrate(steps, k), target)
        if ({piece.masks for piece in result.pieces} != {raw.decode(x) for x in expected}
                or tuple(sorted({r.tile for r in result.pieces})) != row.tiles
                or raw.decode(proof.union(expected)) != result.union or result.union != row.union):
            raise ValueError('independent threshold', steps, k, target)
        counts['cells'] += 1
        if result.joint is not None:
            point = result.joint
            check_assignment(steps, *point, k)
            if raw.truth(target, *point) != proof.union(expected):
                raise ValueError('joint', steps, k)
            if proof.fixed(steps, *point) != proof.onset(steps, proof.pin(*point)):
                raise ValueError('different pinned threshold')
            counts['pins'] += 1


def cross(part):
    """Test every archived history with every earlier target, varying κ throughout."""
    from physics_first.ring_lag_mismatch_cases import scenarios

    counts = Counter()
    for i, target in enumerate(archived_targets()):
        if i % PARTS['cross'] == part:
            for name, steps, _ in scenarios():
                verify_walks(steps, target, counts)
    print(dict(counts))


def warped(step, flip):
    """Uneven spacings. Transform the bracket and the two circular arcs by endpoints."""
    def bend(x):
        return x*x/H if flip else H-(H-x)**2/H

    def location(x):
        pos = x % (2*H)
        return bend(pos) if pos <= H else 2*H-bend(2*H-pos)

    def arc(answer):
        if answer.eta == H:
            return answer
        left, right = (location(answer.ell+s*answer.eta) for s in (-1, 1))
        if right < left:
            right += 2*H
        return Answer(answer.direction, ((left+right)/2+H) % (2*H)-H, (right-left)/2)

    return Step(bend(step.lo), bend(step.hi), arc(step.forward), arc(step.backward))


def spacings(part):
    """Use each shortest history again with two nonlinear scales and off-grid targets."""
    counts = Counter()
    targets = archived_targets()
    cases = (steps for j in range(5) for steps in histories(4, j).values())
    for i, steps in enumerate(cases):
        if i % PARTS['spacings'] == part:
            for j in (0, 1):
                inputs = tuple(warped(s, j) for s in steps)
                verify_walks(inputs, targets[(i+71*j) % len(targets)], counts)
    print(dict(counts))


PARTS = dict(grids=7, marks=9, cross=3, spacings=3)


def main():
    def reader():
        from tests.ring_lag_mismatch_reader import reader as run
        run()

    modes = dict(ranks=ranks, algebra=algebra, history=history, reader=reader)
    for fn in (grids, marks, cross, spacings):
        modes.update({fn.__name__+str(i): partial(fn, i) for i in range(PARTS[fn.__name__])})
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('part', choices=modes)
    modes[parser.parse_args().part]()


if __name__ == '__main__':
    main()
