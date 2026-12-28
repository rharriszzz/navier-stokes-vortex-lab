"""R426. Extended comparisons against cycle sums, absolute marks and independent certificates."""
import argparse
from collections import Counter
from fractions import Fraction as F
from itertools import chain, product

from physics_first.ring_exact_lag_regions import bands as earlier_bands
from physics_first.ring_hidden import PATTERNS
from physics_first.ring_intervals_regions import RULES, holds, profile
from physics_first.ring_lag_arc import D, H, bands, onset, paths, possible
from physics_first.ring_lag_arc_query import query
from physics_first.ring_lag_arc_regions import limits, segments
from physics_first.ring_lag_sign_regions import profile as signed, selected
from tests import ring_lag_arc_cycles as proof
from tests import ring_lag_arc_sweep as sweep
from tests.test_ring_hidden_archive import geometry
from tests.test_ring_intervals_archive import answer, numbers, record
from tests.test_ring_lag_arc_archive import COST, MODES, center, report, rows, totals
from tests.test_ring_lag_archive import known


def check_ranks():
    """Each track must fix the weak order of every possible phase boundary."""
    seen = {}
    count = 0
    for p in proof.reports():
        scale, a, b = p
        cuts, codes = proof.track(*p)
        order = {t: i for i, t in enumerate(cuts)}
        levels = [c*scale+i*a+j*b for c, i, j in proof.levels()]
        ranks = tuple(order.get(t, -1 if t < 0 else len(cuts)) for t in levels)
        if seen.setdefault(codes, ranks) != ranks:
            raise ValueError('a cycle track lost an endpoint')
        count += 1
    if len(set(seen.values())) != len(seen):
        raise ValueError('ambiguous ranks')
    for codes, (scale, a, b) in proof.sequences()[0].items():
        cuts = proof.track(scale, a, b)[0]
        for y in (0, a, b, -a, -b):
            for n in range(-6, 7):
                t = n*scale+y
                if abs(t) <= 4*scale and t not in cuts:
                    raise ValueError('missing translated level')
        # Independently evaluate every inequality at contacts and between them.
        for code, t in zip(codes, proof.interleave(list(map(F, cuts))), strict=True):
            found = sum(1 << j for j, (c, u, v, w) in enumerate(proof.forms())
                        if c*scale+u*a+v*b+w*t > 0)
            if found != code:
                raise ValueError('cycle sweep', a, b, t)
    print(count, 'center reports,', len(seen), 'tracks with distinct endpoint orders.', flush=True)


def check_cells():
    """Test each consecutive range of true-offset cells, even at boundary contact."""
    count = points = extra = 0
    for codes, p in proof.sequences()[0].items():
        scale, a, b = p
        cuts = proof.track(*p)[0]
        unit = 5*scale
        a, b = F(a, unit), F(b, unit)
        exact, spans = proof.grid(codes)
        minimal = proof.minimal(*p)
        order = {F(t, unit): i for i, t in enumerate(cuts)}

        def rank(x):
            return -1 if x < -D else len(cuts) if x > D else order[x]

        records = []
        for pos, (key, n) in enumerate(proof.OPTIONS):
            pair = geometry()[n]
            if bands(pair, a, b, 0, key) != earlier_bands(pair, D, a, b, key):
                raise ValueError('common-lag bands', n, key, p)
            additional = segments(n, a, b, key)
            if additional != minimal[key, n]:
                raise ValueError('minimal blocks', n, key, p)
            extra += len(additional)
            terms = [(rank(t.lower), rank(t.upper), t.shared) for t in paths(pair, a, b)[key]]
            crossings = [(rank(y+s), rank(x+s)) for x, y in additional for s in (-D, F(0), D)
                         if -D < x+s and y+s < D]
            records.append((1 << pos, terms, crossings))

        for step, expected in enumerate(exact):
            if not 2*order[-H] <= step <= 2*order[H]:
                continue
            yes = sum(bit for bit, terms, _ in records if any(2*u < step < 2*v for u, v, _ in terms))
            if yes != expected:
                raise ValueError('point with a common lag', p, step)
            points += len(records)

        # A closed arc meets cells i to j iff its lower endpoint is in
        # [t_i,t_{i+1}) and its upper endpoint is in (t_j,t_{j+1}].
        for i, row in enumerate(spans):
            for j, (u, r) in row.items():
                if cuts[j]-cuts[i+1] >= 4*scale:
                    continue
                shared = active = 0
                additional = 0
                for bit, terms, crossings in records:
                    for lo, hi, overlap in terms:
                        if lo <= j and i < hi:
                            active |= bit
                            if overlap:
                                shared |= bit
                                break
                    if any(lo <= j and i < hi for lo, hi in crossings):
                        additional |= bit
                if (shared, active, shared | additional) != (u, r, r):
                    raise ValueError('arc disagrees with cycle cells', p, i, j)
                count += len(records)
    print(points, 'point decisions including both raw half steps.', flush=True)
    print(count, 'block decisions per mode,', extra, 'minimal additional segments.', flush=True)


def check_prior():
    """Identify whole earlier envelopes, including half-step wrap and strict signs."""
    checked = full = 0
    for codes, p in proof.sequences()[0].items():
        scale, a, b = p
        a, b = F(a, 5*scale), F(b, 5*scale)
        cuts = proof.track(*p)[0]
        values = sorted({abs(t) for t in cuts if abs(t) <= 2*scale})
        for v in proof.interleave([F(t, 5*scale) for t in values]):
            before = profile(D, a, b, v)
            both = sweep.answers(a, b, 0, v)[2]
            for k in proof.COUNTS:
                mask = tuple(n for n in proof.NUMBERS if holds(RULES[n, k], before))
                if mask != proof.unpack(both, k):
                    raise ValueError('R423', a, b, v, k)
                checked += 1
            for label, x in (('negative', -v/2), ('positive', v/2)):
                arc = sweep.answers(a, b, x, v/2)[2]
                tests = signed(D, a, b, v)
                for k in proof.COUNTS:
                    old = selected(proof.NUMBERS, tests, k, label)
                    if old != proof.unpack(arc, k):
                        raise ValueError('R424', a, b, v, k, label)
                    checked += 1
        for x in proof.interleave([F(t, 5*scale) for t in cuts if abs(t) <= 2*scale]):
            if x == H:
                continue
            if sweep.answers(a, b, x, H)[2] != both:
                raise ValueError('full circle', p, x)
            full += 1
    print(checked, 'earlier center and sign controls,', full, 'full-circle reports.', flush=True)


def cells():
    check_ranks()
    check_cells()
    check_prior()


def first(rows, pos, mode):
    bit = 1 << pos
    for lo, hi, bits in rows:
        if bits[mode] & bit:
            return lo, not hi
    return None


def radii():
    """All measured levels on every distinct track. Compare two projections with events."""
    tally = Counter()
    for scale, u, v in proof.sequences()[0].values():
        a, b = F(u, 5*scale), F(v, 5*scale)
        for x in sweep.centers(scale, u, v):
            ell = F(x, 20*scale)
            pieces = sweep.changes(a, b, ell)
            for pos, (key, n) in enumerate(proof.OPTIONS):
                pair = geometry()[n]
                compact = limits(n, pair, a, b, ell, key)
                if compact.exact != bool(pieces[0][2][0] & (1 << pos)):
                    raise ValueError('exact nominal', a, b, ell, key, n)
                for m, label in enumerate(('union', 'arc'), 1):
                    expected = first(pieces, pos, m)
                    got = onset(pair, a, b, ell, key, label)
                    if got != expected or compact[m] != expected:
                        raise ValueError('onset', a, b, ell, key, n, m, got, compact, expected)
                    if not got:
                        tally['never'] += 1
                    elif got.attained:
                        tally['attained'] += 1
                    elif not got.radius:
                        tally['open_zero'] += 1
                    else:
                        tally['positive'] += 1
                if compact.strict():
                    tally['strict'] += 1
            tally['nominal'] += 1
            tally['pieces'] += len(pieces)
    print(dict(tally))


def read_marks(n, a, b, ell, eta, key, mode, item):
    """Use distance to the nearest absolute mark, including the shifted references."""
    phases = []
    for cell, side in zip(item.x, (item.a, item.b), strict=True):
        p, q, s, lag = side
        raw = q-p
        # Distance to all nearby copies of the measured value, before wrapping.
        dist = min(abs(raw-ell+k*D) for k in (-1, 0, 1))
        if not (0 <= p < D and 0 <= q < D and a <= s <= b and dist <= eta
                and -H <= lag < H and (raw-lag) % D == 0):
            raise ValueError('calibration', n, item, ell, eta)
        phases.append((PATTERNS[cell].sample(D), p, q, s))
    if (phases[0][0] == phases[1][0]) != (n in known()):
        raise ValueError('horizontal phase', n, item)
    if mode != 'arc' and item.a.lag != item.b.lag:
        raise ValueError('two different lags in a shared construction')
    for reverse in (False, True):
        marks = [(r['steps'], r['start'], r['end'], answer(r['gaps'], key))
                 for r in record(n, D, phases, reverse)]
        if marks[0] != marks[1]:
            raise ValueError('absolute marks', key, n, item, marks)


def marks():
    """Check the first admissions on every contact and intervening true-offset piece."""
    tally = Counter()
    for scale, u, v in proof.sequences()[0].values():
        cuts = proof.track(scale, u, v)[0]
        a, b = F(u, 5*scale), F(v, 5*scale)
        for ell in proof.interleave([F(t, 5*scale) for t in cuts if abs(t) <= 2*scale]):
            if ell == H:
                continue
            pieces = sweep.changes(a, b, ell)
            tally['nominal'] += 1
            for pos, (key, n) in enumerate(proof.OPTIONS):
                bit = 1 << pos
                seen = set()
                for m, label in enumerate(('union', 'arc'), 1):
                    for lo, hi, values in pieces:
                        if values[m] & bit:
                            break
                    else:
                        if possible(geometry()[n], a, b, ell, H, key, label):
                            raise ValueError('unexpected full-circle witness')
                        tally['absent'] += 1
                        continue
                    if hi and possible(geometry()[n], a, b, ell, lo, key, label):
                        raise ValueError('wrong boundary attainment')
                    item = possible(geometry()[n], a, b, ell, hi, key, label)
                    if not item:
                        raise ValueError('missing witness')
                    tally['present'] += 1
                    if (hi, item) not in seen:
                        read_marks(n, a, b, ell, hi, key, label, item)
                        seen.add((hi, item))
                        tally['checked'] += 1
                        tally['distinct_offsets'] += item.a.lag != item.b.lag
    print(dict(tally))


def groups():
    """Read each certified map, problem and measurement with each possible geometry set."""
    points = {}
    for row in rows('results'):
        points.setdefault(numbers(row), (report(row), row['choice'], row['mode']))
    checked = missing = 0
    for row in rows('groups'):
        p, key, mode = points[numbers(row)]
        site = None if row['case'] == 'all' else (row['case'], F(row['width_mm']))
        lines = query(*p, key, mode, row['horizontal'], row['problem'], row['measurement'], site, limit=0)
        if row['eligible_orders'] == '0':
            if lines[-1] != 'No signed circulation link on this map.':
                raise ValueError('missing link', lines)
            missing += 1
        else:
            labels = ('orders', 'comparisons', 'disjoint')
            counts = [part for k in labels for part in (k, row[k])]
            if lines[-1].split() != [mode, *counts]:
                raise ValueError('reader counts', lines, counts)
        checked += 1
    if (checked, missing) != (3520, 320):
        raise ValueError('reader inventory')
    print(checked, 'groups including', missing, 'with no link.', flush=True)


def check_table(lines, answers, measurement, horizontal):
    for line, mode, bits in zip(lines, MODES, answers, strict=True):
        cells, least = [], 'fail'
        for key, cost in zip(proof.COUNTS, COST, strict=True):
            r = totals()[proof.unpack(bits, key), measurement, horizontal]
            cells.append(r['comparisons']+'/'+r['disjoint'])
            if least == 'fail' and r['comparisons'] == '0':
                least = cost
        if line.split() != [mode, *cells, least]:
            raise ValueError('comparison or minimum', measurement, horizontal, line, cells, least)


def compare():
    """Test every printed comparison and independently recover the full radius partition."""
    checked = pieces = 0
    centers = set()
    for row in chain(rows('results'), rows('examples')):
        if row['choice'] != 'none' or row['mode'] != 'exact':
            continue
        p = report(row)
        centers.add(p[:3])
        for m, h in product(('position', 'combined'), ('hidden', 'known')):
            lines = query(*p, mode='compare', measurement=m, horizontal=h)
            check_table(lines[-3:], sweep.answers(*p), m, h)
            checked += 1

    for p in sorted(centers):
        # All seven geometries survive the hidden x selection on positions.
        lines = query(*p, mode='radii')
        idx = [i for i, line in enumerate(lines) if line.startswith('η ')]
        for i, (lo, hi, bits) in zip(idx, sweep.changes(*p), strict=True):
            label = f'η ({lo}, {hi}]' if hi else 'η {0}'
            if lines[i] != label:
                raise ValueError('radius range', p, lines[i], label)
            check_table(lines[i+2:i+5], bits, 'position', 'hidden')
            pieces += 1
    if (checked, len(centers)) != (2236, 325):
        raise ValueError('comparison inventory')
    print(checked, 'comparison tables and', pieces, 'radius pieces.', flush=True)


def displays():
    """Verify exact endpoint notation in every band, segment and onset display."""
    weights = {int(r['geometry']): int(r['orders']) for r in rows('geometry')}

    def onset_text(row, prefix):
        value = row[prefix+'_infimum']
        if not value:
            return 'never'
        return ('≥' if row[prefix+'_attained'] == '1' else '>')+value

    checked = Counter()
    for name, mode in (('ranges', 'bands'), ('segments', 'segments'), ('onsets', 'onsets')):
        samples = {}
        for row in rows(name):
            p = (*center(row), F(row['ell']) if 'ell' in row else None,
                 F(row['eta']) if 'eta' in row else None, row['choice'])
            samples.setdefault(p, {})[int(row['geometry'])] = row
        for p, records in samples.items():
            lines = []
            for n, r in records.items():
                lines.append(f'geometry {n}    comparisons {weights[n]}')
                if name == 'onsets':
                    extra = r['arc_only'].replace(',', ', ') or 'none'
                    u, a = (onset_text(r, label) for label in MODES[1:])
                    lines.append(f'  union {u}    arc {a}    arc only {extra}')
                else:
                    fields = MODES if name == 'ranges' else ('exact', 'cross')
                    lines.extend(f'  {label} {r[label] or "none"}' for label in fields)
                checked[mode] += 1
            if query(*p, mode=mode)[-len(lines):] != lines:
                raise ValueError('geometry display', name, p)
    if checked != {'bands': 10332, 'segments': 6076, 'onsets': 9100}:
        raise ValueError('display inventory')
    print('Geometry records', dict(checked), flush=True)


def reader():
    groups()
    compare()
    displays()


if __name__ == '__main__':
    modes = dict(cells=cells, radii=radii, marks=marks, reader=reader)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=modes)
    modes[parser.parse_args().mode]()
