"""R432 extended checks. Invoke each part in its own bounded process."""
import argparse
from collections import Counter
from fractions import Fraction as F
from functools import cache, partial
from itertools import combinations_with_replacement, product

from physics_first.ring_lag_steps import (Answer, H, Interval, Region, Step, bounds,
                                         calibrate, magnitudes, readings, realize, region)
from physics_first.ring_lag_steps_audit import Target, evaluate
from tests import ring_lag_steps_oracle as direct


def check_assignment(steps, m, p, separate):
    choices = realize(steps, m, p, separate=separate)
    for step, (x, y) in zip(steps, choices, strict=True):
        if x != y and not separate:
            raise ValueError('different magnitudes in a pair')
        for raw, answer in ((x, step.forward), (-y, step.backward)):
            if not (step.lo <= abs(raw) <= step.hi
                    and direct.direction(raw, m, p) == answer.direction
                    and direct.distance(raw, answer.ell) <= answer.eta):
                raise ValueError('step not recovered', step, m, p, x, y)


@cache
def rank_mask(n, zones):
    """All edge orders admitted by a union of regions. Check cuts and disjointness."""
    edges = direct.lattice(n)
    answer = 0
    scale = 20*n
    for z in zones:
        for s in z[:2]:
            if not (0 <= s.lo <= s.hi <= H and (s.lo*scale) % 8 == (s.hi*scale) % 8 == 0):
                raise ValueError('unexpected cut', z, n)
        points = [(F(m, scale), F(p, scale)) for m, p in edges]
        bits = sum(1 << i for i, point in enumerate(points) if direct.accepts(z, *point))
        if not bits or bits & answer:
            raise ValueError('empty or overlapping region', z, zones)
        answer |= bits
    return answer


def ranks():
    """Sweep all bracket and circular reading orders with both step conventions."""
    counts = Counter()
    for n, fields in direct.rank_cases():
        scale = 20*n
        a, b, c, r, d, t = (F(x, scale) for x in fields)
        expected, paired, separate = direct.raw(n, fields)
        counts['windows'] += 1
        counts['edges'] += len(direct.lattice(n))
        for i, (u, v) in enumerate(direct.PAIRS):
            step = Step(a, b, Answer(u, c, r), Answer(v, d, t))
            if i == 0:
                found = readings(step)
                if direct.x_sets(step) != found:
                    raise ValueError('reading intervals', step)
                for spans, mask in zip(found, expected, strict=True):
                    actual = sum(1 << x for x in range(8*n+1)
                                 if any(direct.inside(s, F(x, scale)) for s in spans))
                    if actual != mask:
                        raise ValueError('true magnitudes', step)
                counts[f'common_{len(found[2])}'] += 1
            counts['directions'] += 1
            counts['lost_history'] += bool(separate[i]) and not paired[i]
            counts['narrower'] += bool(paired[i]) and paired[i] != separate[i]
            counts['lost_pairs'] += (paired[i] ^ separate[i]).bit_count()
            if paired[i] & ~separate[i]:
                raise ValueError('separate exclusion')
            for split, wanted in ((False, paired[i]), (True, separate[i])):
                zones = calibrate((step,), separate=split)
                if rank_mask(n, zones) != wanted:
                    raise ValueError('edge order', step, split, zones, wanted)
                counts['decisions'] += len(direct.lattice(n))
                for z in zones:
                    m, p = z.point()
                    check_assignment([step], m, p, split)
                    if magnitudes(step, m, p) != direct.x_sets(step, (m, p)):
                        raise ValueError('actual steps', step, m, p)
                    counts['assigned'] += 1
                    counts['strict'] += z.order != 'free'
    print(dict(counts))


def all_intervals(n):
    for a, b in combinations_with_replacement((H*i/n for i in range(n+1)), 2):
        for l, r in product((False, True), repeat=2):
            if a < b or l and r:
                yield Interval(a, b, l, r)


def _extent(inside, nodes):
    """The lattice has three probes in every gap. Infer projections without formulas."""
    lo, hi = min(inside), max(inside)
    return (max(t for t in nodes if t <= lo), min(t for t in nodes if t >= hi),
            lo in nodes, hi in nodes)


def algebra():
    """All orders of four interval ends relative to 0 and h, then two strict cuts."""
    counts = Counter()
    for n in (2, 5):
        nodes = [H*i/n for i in range(n+1)]
        tests = list(direct.probes(nodes))
        normal = set()
        intervals = list(all_intervals(n))
        for x, y in product(intervals, repeat=2):
            overlap = Region(x, x).meet(Region(y, y))
            for t in {t for pair in tests for t in pair}:
                expected = direct.inside(x, t) and direct.inside(y, t)
                if expected != bool(overlap and direct.accepts(overlap, t, t)):
                    raise ValueError('intersection', x, y, t)
            counts['intervals'] += 1
            for op in ('free', 'm<p', 'p<m'):
                actual = region(x, y, op)
                raw = x, y, op
                inside = [(m, p) for m, p in tests if direct.accepts(raw, m, p)]
                if not inside:
                    if actual:
                        raise ValueError('empty projection', raw)
                    counts['empty'] += 1
                    continue
                expected_axes = tuple(_extent(axis, nodes) for axis in zip(*inside, strict=True))
                if actual is None or actual[:2] != expected_axes:
                    raise ValueError('projection', raw, expected_axes, actual)
                if not direct.accepts(raw, *actual.point()):
                    raise ValueError('missing point')
                if [t for t in tests if actual.admits(*t)] != inside:
                    raise ValueError('different region', raw, actual)
                normal.add(actual)
                counts['nonempty'] += 1
        if n == 2:
            masks = {z: rank_mask(n, (z,)) for z in normal}
            for x, y in product(normal, repeat=2):
                q = x.meet(y)
                if (masks.get(q) if q else 0) != masks[x] & masks[y]:
                    raise ValueError('region intersection', x, y)
                counts['meets'] += 1
    print(dict(counts))


def generators(n, separate):
    """One real paired input per attainable one-observation relation."""
    known = {}
    for _, fields in direct.rank_cases(grid=n):
        masks = direct.raw(n, fields)[1+int(separate)]
        for (u, v), bits in zip(direct.PAIRS, masks, strict=True):
            if bits not in known:
                a, b, c, r, d, t = (F(x, 20*n) for x in fields)
                known[bits] = Step(a, b, Answer(u, c, r), Answer(v, d, t))
    return known


@cache
def histories(n, separate):
    """Finite intersection closure. One shortest history for every possible relation."""
    full = (1 << len(direct.lattice(n)))-1
    result = {full: ()}
    work = [full]
    seeds = generators(n, separate)
    checks = Counter(generators=len(seeds))
    for before in work:
        for mask, step in seeds.items():
            after = before & mask
            checks['transitions'] += 1
            if after not in result:
                result[after] = (*result[before], step)
                work.append(after)
    return result, checks


def history():
    n = 4
    counts = Counter()
    lattice = direct.lattice(n)
    grid = [H*i/(4*n) for i in range(4*n+1)]
    for split in (False, True):
        prefix = 'separate_' if split else 'paired_'
        records, checks = histories(n, split)
        for key, count in checks.items():
            counts[prefix+key] = count
        for bits, steps in records.items():
            counts[prefix+'lists'] += 1
            counts[prefix+'length_'+str(len(steps))] += 1
            zones = calibrate(steps, separate=split)
            if rank_mask(n, zones) != bits:
                raise ValueError('history', steps, zones)
            if rank_mask(n, calibrate(reversed(steps), separate=split)) != bits:
                raise ValueError('different on reversing observations')
            if rank_mask(n, calibrate(steps+steps, separate=split)) != bits:
                raise ValueError('different on repeating observations')
            if not bits:
                if bounds(zones) or bounds(zones, close=True):
                    raise ValueError('empty history gained bounds')
                continue
            for z in zones:
                check_assignment(steps, *z.point(), split)
            # Include three positions in each gap to test the join of independent probes.
            actual = {(i, j) for i, m in enumerate(grid) for j, p in enumerate(grid)
                      if any(direct.accepts(z, m, p) for z in zones)}
            for (i, j), (s, t) in combinations_with_replacement(actual, 2):
                if (max(i, s), max(j, t)) not in actual:
                    raise ValueError('not closed under maxima', steps)
                counts['joins'] += 1
            hull, = bounds(zones)
            axes = tuple(_extent([grid[i] for i in axis], grid[::4]) for axis in zip(*actual, strict=True))
            if hull[:2] != axes:
                raise ValueError('marginal endpoints')
            counts[prefix+'strict_relaxations'] += rank_mask(n, (hull,)) != bits
            counts[prefix+'omitted_edges'] += len(lattice)-bits.bit_count()
    print(dict(counts))


def archived_targets():
    from tests.test_ring_lag_edges_archive import rows

    points = {}
    for r in rows('minimum'):
        t = Target(*(F(r[k]) for k in ('a', 'b', 'nu')), r['direction'], F(r['ell']), F(r['eta']))
        if points.setdefault(int(r['grid']), t) != t:
            raise ValueError('wrong target', r)
    if sorted(points) != list(range(1, 232)):
        raise ValueError('target inventory')
    return list(points.values())


def check_grid(grid, result, expected):
    """Compare coverage and every order on each open cell, edge and contact."""
    states = {direct.decode(bits): area for bits, area in grid.target.items()}
    wanted = None
    for bits, area in grid.target.items():
        if bits is not None and area & expected:
            wanted = (wanted or 0) | bits
    found = 0
    for z, answer in result.pieces:
        active = grid.bitmap(z)
        if active & found or active & ~states[answer]:
            raise ValueError('target partition or orders', z, answer)
        found |= active
    if found != expected or result.union != direct.decode(wanted):
        raise ValueError('lost edge pair or decision', result)
    if (wanted is None) != (result.joint is None):
        raise ValueError('lost joint assignment')
    return wanted


def grids(part):
    """Every attainable history relation on five levels against every R431 target grid."""
    n = 4
    counts = Counter()
    catalog = [(split, bits, steps, calibrate(steps, separate=split))
               for split in (False, True) for bits, steps in histories(n, split)[0].items()]
    for index, target in enumerate(archived_targets()):
        if index % PARTS['grids'] != part:
            continue
        grid = direct.Grid(n, target)
        counts['targets'] += 1
        for split, bits, steps, zones in catalog:
            result = evaluate(zones, target)
            expected = grid.lift(bits)
            wanted = check_grid(grid, result, expected)
            counts['separate' if split else 'paired'] += 1
            counts['probes'] += len(grid.points)
            counts['inside'] += expected.bit_count()
            counts['pieces'] += len(result.pieces)
            counts['feasible_pieces'] += sum(x.masks is not None for x in result.pieces)
            if wanted is not None:
                m, p = result.joint
                check_assignment(steps, m, p, split)
                if direct.truth(target, m, p) != wanted:
                    raise ValueError('one band', result)
                counts['joint'] += 1
                counts['matched_bits'] += wanted.bit_count()
            if not split:
                exact = evaluate(bounds(zones), target)
                closed = evaluate(bounds(zones, close=True), target)
                if exact.union != result.union:
                    raise ValueError('marginal union')
                counts['extra_answers'] += bool({x.masks for x in exact.pieces}
                                                - {x.masks for x in result.pieces})
                counts['changed_when_closed'] += closed.union != result.union
                counts['rescued_by_closure'] += closed.joint is not None and result.joint is None
    print(dict(counts))


def at_edges(m, p):
    """A history known to include this pair, without supplying the edges to the solver."""
    def observed(x, radius):
        def obs(t, e):
            return Answer(direct.direction(t, m, p), -H if t == H else t, e)

        return Step(max(F(0), x-radius), min(H, x+radius),
                    obs(x, radius), obs(-x, radius/2))

    # The seam, an exact included step, and a bracket straddling the intermediate step.
    mid = (m+p)/2 if m != p else (m+H)/2
    return observed(H, F(0)), observed(min(m, p), F(0)), observed(mid, H/5)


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
        steps = at_edges(m, p)
        zones = calibrate(steps)
        if sum(direct.accepts(z, m, p) for z in zones) != 1:
            raise ValueError('known edge excluded')
        result = evaluate(zones, target)
        old = direct.truth(target, m, p)
        if old is None or old != previous.answer(*setting, ell, eta):
            raise ValueError('original report', target, m, p)
        x, y = result.joint
        check_assignment(steps, x, y, False)
        answer = direct.truth(target, x, y)
        if answer is None or old & ~answer or direct.decode(answer) != result.union:
            raise ValueError('profile', target, result)
        if evaluate(bounds(zones), target).union != result.union:
            raise ValueError('independent limits', result)
        counts[d] += 1
        counts['changed'] += old != answer
        counts['exact'] += eta == 0
        counts['steps'] += len(steps)
        for bit, (key, number) in enumerate(direct.graph.OPTIONS):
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
                if direct.direction(lag, x, y) != d or direct.distance(lag, ell) > eta:
                    raise ValueError('wrong report', item)
            counts['constructed'] += 1
            counts['distinct'] += lags[0] != lags[1]
            counts['across_wrap'] += abs(lags[0]-lags[1]) > H
            counts['opposite'] += lags[0]*lags[1] < 0
    print(dict(counts))


PARTS = dict(grids=3, marks=7)


def main():
    from tests.ring_lag_steps_reader import reader

    modes = dict(ranks=ranks, algebra=algebra, history=history, reader=reader)
    for fn in (grids, marks):
        modes.update({fn.__name__+str(i): partial(fn, i) for i in range(PARTS[fn.__name__])})
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('part', choices=modes)
    modes[parser.parse_args().part]()


if __name__ == '__main__':
    main()
