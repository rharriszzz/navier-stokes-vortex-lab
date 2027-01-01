"""Check captured R438 reader output against the original command arguments.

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

from tests import check_ring_lag_bias_examples as earlier
from tests import ring_lag_reference_inclusion as inclusion
from tests import ring_lag_reference_oracle as proof
from tests import ring_lag_bias_reader as read
from tests import ring_lag_steps_reader as marks
from tests import test_ring_lag_reference_archive as archive
from tests.ring_lag_edges_reader import parse
from tests.ring_lag_mismatch_reader import MISSING, cut
from tests.ring_lag_zero_reader import header, intervals
from tests.test_ring_lag_edges_archive import possible_offsets
from tests.test_ring_lag_mismatch_archive import state
from tests.test_ring_lag_steps_archive import Record, least
from tests.test_ring_lag_zero_archive import RawPair, first_tile

paths, raw = proof.paths, proof.raw
PREFIX = '    python -BS -m physics_first.ring_lag_reference_query '


HEADINGS = ('Fixed endpoints · r± = a±, w = z', 'Same scale · r± = a± + u, w = z − u')


def pair(text):
    obs = earlier.pair(text)
    if len(text.split()) == 8:
        h = proof.H
        return RawPair(obs.step, (-3*h, 4*h), (-4*h, 3*h))
    return obs


def indicated(lines, history, k, target, choice, counts):
    """Check the input letters before using the old numerical header tests."""
    for j in range(len(history)):
        n = lines.i+2+2*j
        assert re.fullmatch(r'  a\+ \[\S+, \S+\], a− \[\S+, \S+\]', lines.data[n])
        lines.data[n] = lines.data[n].replace('a+', 'r+').replace('a−', 'r−')
    header(lines, history, k, target, choice, counts)


class Request(earlier.Request):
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
        indicated(lines, self.h, self.k, self.target, self.choice, counts)
        lines.take('D is the largest absolute change between consecutive checks. All lengths in µm.')


def witness(lines, req, model, m, p, counts):
    """Verify both absolute scales from the actual printed numbers."""
    assert all(raw.inside(a, x) for a, x in zip(req.edges, (m, p), strict=True))
    d, u, interval, need = lines.match(
        r'  D (\S+) · u (\S+) · keeping w fixed across the sweep · u in (.+) · least β (\S+)')
    u = F(u)
    steps, shown = [], []
    for i, c in enumerate(req.c, 1):
        values = lines.match(f'  pair {i} · '+r'w (\S+) · a\+ (\S+), a− (\S+)'
                             r' · z (\S+) · r\+ (\S+), r− (\S+) · x\+ (\S+), x− (\S+)'
                             r' · difference (\S+) · (.+)')
        w, a, t, z, r, s, x, y, gap = map(F, values[:-1])
        assert gap == abs(x-y)
        if c is None:
            assert values[-1] == 'unread'
            counts['unread'] += 1
        else:
            label, value = values[-1].split()
            assert label == 'residual' and F(value) == z-c-u
            counts['residuals'] += 1
        steps.append((z, x, y, r, s))
        shown.append((w, a, t))
        counts['endpoint_pairs'] += 1
        counts['translated'] += a != r
    actual = proof.validate(req.h, req.k, req.r, req.c, req.e, req.b, model.mode,
                            (m, p, u, steps, shown))
    lo, hi, left, right = parse(interval)
    assert left and right and (F(d), lo, hi, F(need)) == actual
    changes, = lines.match(r'  Signed changes · (.+)')
    printed = [] if changes == 'none' else list(map(F, changes.split()))
    assert printed == [t[0]-s[0] for s, t in pairwise(steps)]
    cap, closed = model.peak(req.b)
    assert actual[0] < cap or closed and actual[0] == cap
    counts['paths'] += 1
    return actual[0]


def positions(lines, req, model, rect, counts):
    for relative, label in enumerate(('Physical z', 'Indicated w')):
        parts = lines.match('  '+label+r' ranges, dependent · (.+)')[0].split(' · ')
        if relative:
            for j, text in enumerate(parts, 1):
                if text not in ('no checks', 'impossible'):
                    assert text.startswith(f'w{j} ')
                    parts[j-1] = 'z'+text[1:]
        read.positions(parts, model.sections(req.b, rect, relative=relative), counts)


def motion(lines, req, model, counts):
    if '--paths' in req.args:
        threshold, signed = lines.match(r'  Some \(u, z path\) only here before target · β (\S+) · u in (.+)')
        wanted = inclusion.exclusive(req.h, req.k, req.r, req.c, req.e, model.mode, req.edges)
        assert tuple(intervals(signed)) == wanted
        assert cut(threshold) == archive.condition(inclusion.first(wanted))
        counts['exclusive'] += 1
    earlier.profile(lines, model, counts)
    b = req.b
    if b is None:
        return
    assert F(lines.match(r'Calibration at β = (\S+)')[0]) == b
    peak = model.peak(b)
    if peak is None:
        lines.take('  impossible history')
        return
    assert tuple(intervals(lines.match(r'  Possible u · (.+)')[0])) == model.offsets(b)
    counts['corrections'] += 1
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


def calibration(lines, req, model, counts):
    assert cut(lines.match(r'  History β (\S+)')[0]) == archive.condition(model.start)
    counts['calibration_onsets'] += 1
    if req.b is None:
        return
    good = paths.admitted(model.start, req.b)
    sets = earlier.regions(lines, req, model, 'possible history' if good else 'impossible history', counts)
    if good:
        m, p = map(F, lines.match(r'  Example m (\S+), p (\S+)'))
        assert archive.accepts(sets, m, p)
        witness(lines, req, model, m, p, counts)
    if '--support' in req.args:
        positions(lines, req, model, req.edges, counts)


def tiles(lines, req, model, hit, counts):
    if '--support' in req.args and req.pool:
        earlier.supports(lines, req, model, hit, counts)
    sets = earlier.regions(lines, req, model, state(set(hit.values())), counts)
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
        actual, = lines.match(r'  Possible u in this tile · (.+)')
        assert tuple(intervals(actual)) == model.offsets(req.b, req.boxes[i])
        counts['corrections'] += 1
        if '--support' in req.args:
            positions(lines, req, model, req.boxes[i], counts)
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
    lines = earlier.Lines(text)
    req.inputs(lines, counts)
    for mode, heading in zip(archive.MODES, HEADINGS, strict=True):
        model = proof.prepare(req.h, req.k, req.r, req.c, req.e, mode, req.edges)
        lines.take(heading)
        motion(lines, req, model, counts)
        if req.target:
            hit = earlier.timeline(lines, req, model, counts)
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
    assert len(set(commands)) == len(commands) == 175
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
