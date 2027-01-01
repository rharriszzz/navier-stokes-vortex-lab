"""Check captured R437 reader output against the original command arguments.

Read 001, 002, ... in REPLAY.md order or first save them with --capture.
The checks use raw calibration graphs, absolute mark cells, and the same
independent printed assignment checks as the full sweep.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
from fractions import Fraction as F
from hashlib import sha256
from itertools import pairwise
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys
import time
from unittest.mock import patch

from tests import ring_lag_bias_oracle as proof
from tests import ring_lag_bias_reader as read
from tests import ring_lag_steps_reader as marks
from tests import test_ring_lag_bias_archive as archive
from tests.ring_lag_edges_reader import entries, parse
from tests.ring_lag_mismatch_reader import MISSING, cut
from tests.ring_lag_zero_reader import TERMS, header, intervals
from tests.test_ring_lag_edges_archive import possible_offsets
from tests.test_ring_lag_mismatch_archive import state
from tests.test_ring_lag_steps_archive import Answer, Record, Step, eligible, graph, least, orders
from tests.test_ring_lag_zero_archive import RawPair, first_tile

paths, raw = proof.paths, proof.raw
PREFIX = '    python -BS -m physics_first.ring_lag_bias_query '


class Lines:
    def __init__(self, text):
        self.data = text.splitlines()
        self.i = 0

    def peek(self):
        return self.data[self.i] if self.i < len(self.data) else ''

    def __next__(self):
        line = self.data[self.i]
        self.i += 1
        return line

    def take(self, expected):
        marks.take(self, expected)

    def match(self, pattern):
        line = next(self)
        match = re.fullmatch(pattern, line)
        if not match:
            raise ValueError('unrecognized line', pattern, line)
        return match.groups()


def pair(text):
    fields = text.split()

    def answer(i):
        direction = dict(N='negative', U='unresolved', P='positive')[fields[i]]
        return Answer(direction, F(fields[i+1]), F(fields[i+2]))

    step = Step(F(fields[0]), F(fields[1]), answer(2), answer(5))
    h = proof.H
    ends = tuple(map(F, fields[8:])) or (-h, 2*h, -2*h, h)
    return RawPair(step, ends[:2], ends[2:])


class Request:
    """Parse just the documented forms, without the reader's input parser."""

    def __init__(self, command):
        self.args = args = shlex.split(command)[4:]
        name = self.option('scenario')
        if name:
            self.h, k, target = archive.archived()[name]
            r, c, e = archive.radius(name), archive.readings(name), archive.epsilon(name)
        else:
            self.h = tuple(pair(args[j+1]) for j, v in enumerate(args) if v == '--pair')
            k, r, c, e = None, None, (None,)*len(self.h), 0
            target = None
            if '--calibration' not in args:
                left, right = (self.option(v, self.option('exact')) for v in ('a', 'b'))
                target = Record(F(left), F(right), F(self.option('bound')), self.option('direction'),
                                F(self.option('reading')), F(self.option('radius')))
        self.target = None if '--calibration' in args else target
        self.k = F(self.option('mismatch', k))
        self.r = F(self.option('rho', r))
        self.e = F(self.option('epsilon', e))
        self.b = F(self.option('beta')) if '--beta' in args else None
        if '--zeros' in args:
            c = tuple(None if x == '?' else F(x) for x in self.option('zeros').split())
        self.c = (None,)*len(self.h) if '--unread' in args else c
        self.known = None
        self.edges = proof.SQUARE
        if '--edges' in args:
            j = args.index('--edges')
            self.known = tuple(map(F, args[j+1:j+3]))
            self.edges = paths.pin(*self.known)
        self.choice = self.option('counts', 'two')
        self.index = archive.COUNTS.index(self.choice)
        if self.target:
            self.scope()

    def option(self, name, default=None):
        key = '--'+name
        return self.args[self.args.index(key)+1] if key in self.args else default

    def scope(self):
        self.problem = self.option('problem', 'pairs')
        self.horizontal = self.option('horizontal', 'hidden')
        self.measurement = self.option('measurement', 'position')
        self.site = site = self.option('map', 'all')
        selection = self.problem, self.horizontal, self.measurement, site
        item, = (r for r in archive.rows('scopes')
                 if (r['problem'], r['horizontal'], r['measurement'], r['case']) == selection
                 and (site == 'all' or F(r['width_mm']) == F(self.args[self.args.index('--map')+2])))
        self.key = archive.scope(item)
        bank = eligible(*self.key[:3])
        self.order = order = self.option('order')
        if order:
            bank = bank & {int(order)}
        self.size = len(bank)
        self.keep = set(archive.ids(item['order_ids'])) & bank
        self.pool = {int(orders()[n]['geometry']) for n in self.keep}
        # Each custom target here also appears among the verified target tiles.
        ref = next(n for n, (_, _, t) in archive.archived().items() if t == self.target)
        self.boxes = {i: archive.box(row) for i, row in enumerate(archive.tiles(ref), 1)}
        self.truth = {i: archive.answer(ref, i) for i in self.boxes}

    def scores(self, bits):
        data = entries(self.key, bits)
        if not self.order:
            return data
        return tuple((1, 1, self.order) if self.order in v[2].split() else (0, 0, 'none') for v in data)

    def inputs(self, lines, counts):
        if self.target:
            first = next(lines)
            assert first.startswith(f'{self.problem} · {self.measurement} · x {self.horizontal} · ')
            assert first.endswith('eligible orders '+str(self.size))
            if self.order:
                assert f'order {self.order} · ' in first
            if self.site != 'all':
                assert self.site.title() in first
        values = lines.match(r'ρ = (\S+) · fixed ε₀ = (\S+) · correction bound β in \[0, (\S+)\]')
        assert tuple(map(F, values)) == (self.r, self.e, 2*self.r)
        text, = lines.match(r'Readings in order · (.+) · \? means unobserved')
        actual = () if text == 'none' else tuple(None if v == '?' else F(v) for v in text.split())
        assert actual == self.c
        if self.known:
            label = lines.data.pop(lines.i+1)
            match = re.fullmatch(r'Known distances m (\S+), p (\S+)', label)
            assert match and tuple(map(F, match.groups())) == self.known
        header(lines, self.h, self.k, self.target, self.choice, counts)
        lines.take('D is the largest absolute change between consecutive checks. All lengths in µm.')


def profile(lines, model, counts):
    lines.take('β range | bound on every fit | limiting signed change')
    pieces = []
    if model.start == proof.NEVER:
        lines.take('  impossible history')
    while ' | D ' in lines.peek():
        span, op, formula, arrow = lines.match(r'  (.+) \| D (≤|<) (.+) \| (\S+)')
        expr = formula.replace(' ', '').replace('−', '-')
        if 'β' in expr:
            rate, base = expr.split('β')
            slope, level = int(rate or 1), F(base or '0')
        else:
            slope, level = 0, F(expr)
        if arrow == 'none':
            i = sign = 0
        else:
            j, k = (int(v.removeprefix('z')) for v in arrow.split('−'))
            i, sign = min(j, k), j-k
            assert abs(sign) == 1
        pieces.append((parse(span), (level, slope, op == '<'), i, sign))
        counts['formulae'] += 1
    proof.check_profile(model, pieces)


def witness(lines, req, model, m, p, counts):
    assert all(raw.inside(a, x) for a, x in zip(req.edges, (m, p), strict=True))
    return read.check_assignment(lines, req.h, req.k, req.r, req.c, req.e, model.mode, req.b,
                                 m, p, model.peak(req.b), counts)


def motion(lines, req, model, counts):
    profile(lines, model, counts)
    b = req.b
    if b is None:
        return
    assert F(lines.match(r'Calibration at β = (\S+)')[0]) == b
    peak = model.peak(b)
    if peak is None:
        lines.take('  impossible history')
        return
    if model.mode == 'shared':
        assert tuple(intervals(lines.match(r'  Possible u · (.+)')[0])) == model.offsets(b)
        counts['corrections'] += 1
    else:
        assert F(lines.match(r'  Equivalent individual allowance (\S+)')[0]) == min(2*req.r, req.e+b)
    low = model.lower(b)
    bound, op, value = lines.match(r'  A fit exists for change caps (\S+) · every fit has D (≤|<) (\S+)')
    assert cut(bound) == archive.condition(low) and (F(value), op == '≤') == peak
    for label, end, included in [('Small', low[0], not low[1]), ('Large', *peak)]:
        status, m, p = lines.match('  '+label+r' change · (.+) · m (\S+), p (\S+)')
        assert status == ('attained' if included else 'within 0.000001 µm of excluded limit')
        actual = witness(lines, req, model, F(m), F(p), counts)
        delta = actual-end if label == 'Small' else end-actual
        assert delta == 0 if included else 0 < delta < archive.NEAR
        counts['extremes'] += 1
    for i, values in enumerate(model.changes(b), 1):
        text, = lines.match(f'  z{i+1}−z{i} · (.+)')
        assert tuple(intervals(text)) == values
        counts['differences'] += 1



def regions(lines, req, model, title, counts):
    value, status = lines.match(r'At β = (\S+) · (.+)')
    assert F(value) == req.b and status == title
    result = []
    while lines.peek().startswith('  Region '):
        number, terms = lines.match(r'  Region (\d+) · (.+)')
        assert int(number) == len(result)+1
        rows = []
        for term in terms.split(', '):
            var, op, bound = term.split()
            i, j = TERMS[var]
            assert op in ('<', '>', '≤', '≥')
            sign = -1 if op in ('>', '≥') else 1
            rows.append((sign*i, sign*j, sign*F(bound), op in ('<', '>')))
        result.append(rows)
    assert proof.graph.equal(result, model.bands(req.b))
    counts['regions'] += len(result)
    return result


def calibration(lines, req, model, counts):
    assert cut(lines.match(r'  History β (\S+)')[0]) == archive.condition(model.start)
    counts['calibration_onsets'] += 1
    if req.b is None:
        return
    good = paths.admitted(model.start, req.b)
    sets = regions(lines, req, model, 'possible history' if good else 'impossible history', counts)
    if good:
        m, p = map(F, lines.match(r'  Example m (\S+), p (\S+)'))
        assert archive.accepts(sets, m, p)
        witness(lines, req, model, m, p, counts)
    if '--support' in req.args:
        data = lines.match(r'  Individual ranges, dependent · (.+)')[0].split(' · ')
        read.positions(data, model.sections(req.b), counts)


def locators(values, target):
    ids = []
    for k, value in enumerate(target):
        ids.append(str(next((i for i, seq in values.items() if seq[k] == value), '–')))
    return ' '.join(ids)


def summary(lines, req, cells, active, counts):
    total = paths.union(active.values())
    if total is None or not req.size:
        assert cells == [state(set(active.values())) if total is None else MISSING]
        return
    scores = {i: req.scores(bits) for i, bits in active.items() if bits is not None}
    combined = req.scores(total)
    numbers = {i: tuple(v[1] for v in s) for i, s in scores.items()}
    lists = {i: tuple(v[2] for v in s) for i, s in scores.items()}
    ids = tuple(q[2] for q in combined)
    maxima = tuple(map(max, zip(*numbers.values(), strict=True)))
    hits = [bool(s[req.index][0]) for s in scores.values()]
    verdict = 'match throughout' if all(hits) else 'match at some settings' if any(hits) else 'separated'
    costs = sorted({least(req.pool, bits) for bits in active.values() if bits is not None})
    triples = [f'{n}/{d}/{q}' for (n, d, _), q in zip(combined, maxima, strict=True)]
    assert cells == [*triples, least(req.pool, total), verdict, ','.join(costs)]
    lines.take(f'  All lists together · tile {first_tile(lists, ids) or "none"}'
               f' · all maxima together · tile {first_tile(numbers, maxima) or "none"}')
    lines.take(f'  Full list tiles {locators(lists, ids)} · maximum tiles {locators(numbers, maxima)}')
    if '--ids' in req.args:
        lines.take('  union order IDs '+ids[req.index])
    counts['maxima_rows'] += 1


def timeline(lines, req, model, counts):
    events = model.starts(req.target)
    cuts = {i: model.onset(box) for i, box in req.boxes.items()}
    target = min((v for bits, v in events.items() if bits is not None), default=proof.NEVER)
    limits = dict(history=archive.condition(model.start), target=archive.condition(target))
    for column in archive.COUNTS:
        possible = (v for bits, v in events.items()
                    if bits is not None and not req.pool.isdisjoint(graph.unpack(bits, column)))
        limits[column] = archive.condition(min(possible, default=proof.NEVER))
    read.thresholds(lines, limits, req.size, counts)
    lines.take(f'β range | none | lower | two | all | least | saved {req.choice} | local costs')

    def local(d):
        return {i: req.truth[i] for i, cut in cuts.items() if paths.admitted(cut, d)}

    spans = []
    while lines.peek() and lines.peek()[0] in '[({':
        interval, *cells = next(lines).split(' | ')
        span = parse(interval)
        active = local(paths.mid(span))
        summary(lines, req, cells, active, counts)
        spans.append((span, tuple(active)))
        counts['timeline_rows'] += 1
    for (x, _), (y, _) in pairwise(spans):
        assert x[1] == y[0] and x[3] != y[2]
    assert spans[0][0][0] == 0 and spans[-1][0][1] == 2*req.r
    # Check every contact and every open interval between either set of cuts.
    levels = {v for span, _ in spans for v in span[:2]}
    levels.update(v for v, _ in (*cuts.values(), *events.values()) if v <= 2*req.r)
    for d in proof.prior.ordered.probes(2*req.r, levels):
        found, = (keep for span, keep in spans if raw.inside(span, d))
        assert tuple(local(d)) == found and paths.possible(events, d) == set(local(d).values())
    return local(req.b) if req.b is not None else None


def supports(lines, req, model, hit, counts):
    value, = lines.match('Individual ranges for saved '+req.choice+r' at β = (\S+) · dependent across checks')
    assert F(value) == req.b
    for n in sorted(req.pool):
        line, label, *data = next(lines).split(' · ')
        users = [str(i) for i in sorted(req.keep) if int(orders()[i]['geometry']) == n]
        assert line == f'  Geometry {n}' and label == 'orders '+' '.join(users)
        fits = [model.sections(req.b, req.boxes[i]) for i, bits in hit.items()
                if bits is not None and n in graph.unpack(bits, req.choice)]
        sections = None
        if fits:
            sections = tuple(proof.graph.merged(s for parts in group for s in parts)
                             for group in zip(*fits, strict=True))
        read.positions(data, sections, counts)


def tiles(lines, req, model, hit, counts):
    if '--support' in req.args and req.pool:
        supports(lines, req, model, hit, counts)
    sets = regions(lines, req, model, state(set(hit.values())), counts)
    if hit:
        lines.take(f'Tile example | none | lower | two | all | least | saved {req.choice}')
    for i, bits in hit.items():
        label, *cells = next(lines).split(' | ')
        match = re.fullmatch(f'Tile {i} · '+r'm (\S+), p (\S+)', label)
        m, p = map(F, match.groups())
        assert archive.accepts(sets, m, p)
        assert all(raw.inside(v, x) for v, x in zip(req.boxes[i], (m, p), strict=True))
        assert raw.truth(req.target, m, p) == bits
        counts['tiles'] += 1
        if bits is None or not req.size:
            assert cells == ['impossible target' if bits is None else MISSING]
        else:
            data = req.scores(bits)
            expected = 'match' if data[req.index][0] else 'separated'
            assert cells == [*(f'{n}/{d}' for n, d, _ in data), least(req.pool, bits), expected]
            if '--ids' in req.args:
                lines.take('  saved order IDs '+data[req.index][2])
        if model.mode == 'shared':
            actual, = lines.match(r'  Possible u in this tile · (.+)')
            assert tuple(intervals(actual)) == model.offsets(req.b, req.boxes[i])
            counts['corrections'] += 1
        witness(lines, req, model, m, p, counts)
        if bits is None:
            continue
        t = req.target
        text, = lines.match(r'Possible true offsets in µm  (.+)')
        assert intervals(text) == possible_offsets(t.nu, m, p, t.direction, t.ell, t.eta)
        counts['offsets'] += 1
        if req.size:
            # Keep the prior absolute-mark checker intact. Give it exactly
            # the expected example IDs after the order and display filters.
            limit = int(req.option('limit', 1))

            def displayed(key, answer):
                assert key == req.key
                return tuple((n, d, ' '.join(v.split()[:limit]) or 'none') for n, d, v in req.scores(answer))

            with patch.object(marks, 'entries', displayed):
                marks.read_details(lines, req.key, req.choice, t, m, p, counts)


def inspect(command, text, counts):
    req = Request(command)
    lines = Lines(text)
    req.inputs(lines, counts)
    for mode, heading in zip(archive.MODES, read.HEADINGS, strict=True):
        model = proof.prepare(req.h, req.k, req.r, req.c, req.e, mode, req.edges)
        lines.take(heading)
        motion(lines, req, model, counts)
        if req.target:
            hit = timeline(lines, req, model, counts)
            if hit is not None:
                tiles(lines, req, model, hit, counts)
        else:
            calibration(lines, req, model, counts)
        counts['blocks'] += 1
    assert lines.i == len(lines.data), lines.peek()
    counts['commands'] += 1


def capture(commands, folder):
    """Save each invocation and its timing in a new disk directory on Linux."""
    folder.mkdir()
    (folder/'lines').write_text('\n'.join(commands)+'\n', encoding='utf-8')
    for number, command in enumerate(commands, 1):
        path = folder/f'{number:03}'
        timer = path.with_suffix('.time')
        args = shlex.split(command)
        if args[:4] != PREFIX.split():
            raise ValueError('unexpected reader command')
        start = datetime.now(timezone.utc).isoformat()
        meta = dict(command=command, start=start)
        path.with_suffix('.start').write_text(json.dumps(meta))
        before = time.monotonic()
        cmd = ['/usr/bin/time', '-f', '%e %M %x', '-o', str(timer), 'timeout', '420',
               sys.executable, *args[1:]]
        error = path.with_suffix('.err')
        with path.open('xb') as out, error.open('xb') as err:
            job = subprocess.run(cmd, stdout=out, stderr=err, check=False)
        elapsed = time.monotonic()-before
        meta.update(end=datetime.now(timezone.utc).isoformat(), seconds=elapsed, status=job.returncode)
        path.with_suffix('.end').write_text(json.dumps(meta))
        if job.returncode or error.stat().st_size or not path.stat().st_size:
            raise RuntimeError('reader command failed', number, command)
        seconds, rss, status = timer.read_text().split()
        if status != '0' or not 0 < int(rss) <= 1572864 or max(elapsed, float(seconds)) > 420:
            raise RuntimeError('reader resource check', number, command)


def main():
    if not __debug__:
        raise ValueError('enable assertions to check the reader examples')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path, help='outputs 001, 002, ... in guide order')
    parser.add_argument('--capture', action='store_true', help='first save all outputs in a new directory')
    args = parser.parse_args()
    folder = args.directory
    guide = (archive.BASE/'REPLAY.md').read_text(encoding='utf-8')
    commands = [line[4:] for line in guide.splitlines() if line.startswith(PREFIX)]
    assert len(set(commands)) == len(commands) == 151
    if args.capture:
        capture(commands, folder)
    if (folder/'lines').exists():
        assert (folder/'lines').read_text(encoding='utf-8').splitlines() == commands
    files = {p.name for p in folder.iterdir() if p.name.isdigit()}
    assert files == {f'{j:03}' for j in range(1, len(commands)+1)}
    counts = Counter()
    plain, transcript = sha256(), sha256()
    for j, cmd in enumerate(commands, 1):
        data = (folder/f'{j:03}').read_bytes()
        plain.update(data)
        transcript.update(('$ '+cmd+'\n').encode('utf-8')+data)
        try:
            inspect(cmd, data.decode('utf-8'), counts)
        except Exception as exc:
            raise ValueError(f'command {j} failed verification: {cmd}') from exc
    print('Output SHA-256', plain.hexdigest())
    print('Commands and output SHA-256', transcript.hexdigest())
    print('Verified every reader example.', dict(counts))


if __name__ == '__main__':
    main()
