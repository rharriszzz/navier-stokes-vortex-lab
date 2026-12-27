"""R406. First opposite-group matches on a shared ruler with a steady reference."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import pairwise, product
from pathlib import Path

from .ring_contact_check import MEASUREMENTS
from .ring_frontier_check import ends, records
from .ring_movements_check import vector
from .ring_order_inputs import PROBLEMS
from .ring_radius import require
from .ring_rounding import (HALF, Q, START, STOP, ZERO, Band, Length, bands, canonical,
                            divisions, movement, record, relative)
from .ring_rounding_inputs import recover
from .ring_separation import ZERO as NO_SHIFT
from .ring_thresholds import write_csv


def length(name: str, value: Length | None) -> dict:
    fields = (None,)*4 if value is None else (value.x, value.z, value.den, value.decimal)
    return dict(zip((name+s for s in ('_x', '_z', '_den', '_um')), fields, strict=True))


def example(b: Band, delta: Length) -> dict:
    lower, upper = b.phase(delta)
    phase = canonical((lower+upper)/2, delta)
    marks = record(delta, phase)
    require(relative(marks) == b.marks and relative(record(delta, canonical(upper, delta))) == b.marks,
            'phase does not give the stated marks')
    for q, n in zip(Q, marks, strict=True):
        error = phase + delta*n - q
        require(-delta/2 < error <= delta/2, 'outside the rounding cell')
    return dict(**length('delta', delta), **length('lower', lower), **length('upper', upper),
                **length('phase', phase), raw=vector(marks))


def intervals(index: int, b: Band):
    """One row per open piece and per included point, with exact affine bounds."""
    cuts = divisions(b)
    for lo, hi in pairwise(cuts):
        if b.contains(lo):
            yield phase_row(index, b, lo, lo)
        yield phase_row(index, b, lo, hi)
    if b.contains(cuts[-1]):
        yield phase_row(index, b, cuts[-1], cuts[-1])


def phase_row(index, b, lo, hi):
    delta = (lo+hi)/2
    lower, upper = b.phase(delta)
    residual = [q-delta*n for q, n in zip(Q, b.marks, strict=True)]

    def active(value):
        return vector(i for i, r in enumerate(residual) if r == value)

    wrap = 'direct' if lower >= ZERO else 'add' if upper < ZERO else 'split'
    return dict(band=index, kind='point' if lo == hi else 'open',
                **length('lo', lo), **length('hi', hi), lower_by=active(lower+delta/2),
                upper_by=active(upper-delta/2), wrap=wrap, **example(b, delta))


def rulers(tables) -> dict[int, Band]:
    full = dict(enumerate(bands(), 1))
    for index, b in full.items():
        sample = (max(START, b.lo) + min(STOP, b.hi or STOP))/2
        # At the lower limit all admissible phases converge to one point
        # on the circle. The mark there need not give this pattern.
        r = [q-b.lo*n for q, n in zip(Q, b.marks, strict=True)]
        y = max(r)-b.lo/2
        require(b.lo > ZERO and y == min(r)+b.lo/2, 'expected a collapsed phase arc')
        limit = y if y >= ZERO else y+b.lo
        require(relative(record(b.lo, limit)) != b.marks, 'wrong tie at the lower limit')
        tables['bands'].append(dict(band=index, marks=vector(b.marks), **length('lo', b.lo),
                                    **length('hi', b.hi), **length('limit_phase', limit),
                                    **example(b, sample)))
        tables['phases'].extend(intervals(index, b))
    return full


def readings(model, b: Band):
    left = movement(b.marks, model.a.first, model.a.second)
    f, v = movement(b.marks, model.b.first, model.b.second)
    return left, (model.sign*f, model.sign*v)


@dataclass(frozen=True)
class Matches:
    """First and half-step patterns, each with its common pair of signed steps."""

    zero_h: Length
    infimum: Length
    first: dict[int, tuple[int, int]]
    half: dict[int, tuple[int, int]]


def geometry(entries, full, tables) -> dict[int, Matches]:
    """Account for every order by geometry. The R405 sign controls stay separate."""
    results, seen = {}, {}
    counts = Counter((e.geometry, e.link is not None) for e in entries)
    by_band = defaultdict(Counter)
    for e in entries:
        key, m = e.geometry, e.model
        if key in seen:
            require(seen[key] == m, 'changed geometry')
            continue
        seen[key] = m
        v = m.bounds.at_shift(NO_SHIFT)  # R405 uses units of 1/192 µm.
        zero_h = Length(v.x, v.z, 192)
        require(START <= zero_h < STOP, 'unexpected zero-shift bound')
        matches = {}
        for index, b in full.items():
            a, c = readings(m, b)
            if a == c:
                require(zero_h <= b.lo, 'rounded match below R405')
                matches[index] = a
                by_band[index][m.problem, 'position'] += counts[key, True] + counts[key, False]
                by_band[index][m.problem, 'combined'] += counts[key, True]
        require(any(full[k].contains(STOP) for k in matches), 'no match at 2 µm')
        first = min(full[k].lo for k in matches)
        winners = {k: a for k, a in matches.items() if full[k].lo == first}
        half = {k: a for k, a in matches.items() if full[k].contains(HALF)}
        tables['geometry'].append(dict(geometry=key, problem=m.problem, order=e.orientation,
            **ends(m), **length('zero_h', zero_h), **length('inf', first),
            first_bands=vector(winners), half_bands=vector(half), bands=vector(matches)))
        results[key] = Matches(zero_h, first, winners, half)
    require(list(results) == list(range(1, 3291)), 'lost geometry')

    # Compact exclusion evidence. Count each order separately, without
    # requiring one assignment of circulation terms to work for all.
    for row in tables['bands']:
        for p, mode in product(PROBLEMS, MEASUREMENTS):
            row[p+'_'+mode] = by_band[row['band']][p, mode]
    return results


def detail(e, index, steps):
    return dict(**records(e), **ends(e.model), products=vector(e.products), band=index,
                facing_steps=steps[0], far_steps=steps[1])


def summarize(problem, site, mode, group, costs, tables):
    pool = [e for e in group if mode == 'position' or e.link is not None]
    zero_h = min((costs[e.geometry].zero_h for e in pool), default=None)
    first = min((costs[e.geometry].infimum for e in pool), default=None)
    winners = [e for e in pool if costs[e.geometry].infimum == first]
    patterns = {k for e in winners for k in costs[e.geometry].first}
    half = [e for e in pool if costs[e.geometry].half]
    half_patterns = {k for e in half for k in costs[e.geometry].half}
    tables['summary'].append(dict(problem=problem, case=site[0], width_mm=site[1],
        measurement=mode, comparisons=len({(e.alert, e.accurate) for e in group}),
        orders=len(group), eligible=len(pool), **length('zero_h', zero_h), **length('inf', first),
        attained='no' if winners else 'no link', first_maps=len({e.site for e in winners}),
        first_comparisons=len({(e.alert, e.accurate) for e in winners}),
        first_orders=len(winners), first_bands=vector(sorted(patterns)),
        half_orders=len(half), half_bands=vector(sorted(half_patterns))))
    for e in winners:
        for k, steps in costs[e.geometry].first.items():
            tables['ties'].append(dict(scope=site[0], measurement=mode, **detail(e, k, steps),
                                       **length('inf', first)))


def half_step(entries, full, costs, tables):
    """Every match of the movements, and every phase for the Wide control."""
    for e in entries:
        for k, steps in costs[e.geometry].half.items():
            tables['half'].append(detail(e, k, steps))
        if e.site[0] == 'wide' and e.geometry == 1216:
            require(e.link and e.orientation == 'both', 'lost Wide circulation link')
            for k, b in full.items():
                if b.contains(HALF):
                    (f, v), (g, w) = readings(e.model, b)
                    tables['wide'].append(dict(**records(e), band=k, facing_a=f, facing_b=g,
                        far_a=v, far_b=w, **example(b, HALF)))


def run(folder: Path):
    entries = recover()
    tables = defaultdict(list)
    full = rulers(tables)
    costs = geometry(entries, full, tables)
    half_step(entries, full, costs, tables)
    for p in PROBLEMS:
        block = [e for e in entries if e.model.problem == p]
        sites = list(dict.fromkeys(e.site for e in block))
        for site in [*sites, ('all', '')]:
            group = block if site[0] == 'all' else [e for e in block if e.site == site]
            for mode in MEASUREMENTS:
                summarize(p, site, mode, group, costs, tables)
    expected = dict(bands=30, phases=138, geometry=3290, wide=9, half=58, summary=44, ties=405)
    require({k: len(v) for k, v in tables.items()} == expected, 'incomplete rounding inventory')
    folder.mkdir()
    for name, data in tables.items():
        write_csv(folder/(name+'.csv'), data)
        print(name, len(data))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
