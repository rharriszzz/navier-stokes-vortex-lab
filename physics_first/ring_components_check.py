"""R407. First matches when saving two image coordinates before projection."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from .ring_components import (MINIMUM_SEARCH, SINGLE_MARK, WIDE, Axis, Grid, Steps,
                              allowance, axes, grids, marks, projected)
from .ring_components_inputs import groups, recover
from .ring_contact_check import MEASUREMENTS
from .ring_frontier_check import ends, records
from .ring_movements_check import vector
from .ring_order_inputs import PROBLEMS
from .ring_radius import require
from .ring_rounding import Length
from .ring_rounding_check import length
from .ring_separation import ZERO
from .ring_thresholds import write_csv


def example(axis: Axis, delta: F) -> dict:
    """One interior witness and the entire signed arc at this increment."""
    lo, hi = axis.arc(delta)
    phase = axis.sample(delta)
    raw = marks(delta, phase)
    require(Axis.at(delta, phase) == Axis.at(delta, hi % delta) == axis, 'wrong included end')
    require(Axis.at(delta, lo % delta) != axis or hi-lo == delta, 'wrong excluded end')
    for s, n in zip((-1, 0, 1), raw, strict=True):
        require(-delta/2 < phase + n*delta - s <= delta/2, 'wrong nearest mark')
    return dict(lower=lo, upper=hi, phase=phase, raw=vector(raw))


def phases(grid: Grid, delta: F) -> dict:
    return {key+'_'+k: v for key, axis in [('x', grid.x), ('z', grid.z)]
            for k, v in example(axis, delta).items()}


def patterns(tables):
    indices = dict(zip(axes(), range(1, len(axes())+1), strict=True))
    for axis, i in indices.items():
        span = axis.span
        d = span.sample()
        tables['axes'].append(dict(axis=i, negative=axis.negative, positive=axis.positive,
                                   lo=span.lo, hi=span.hi, delta=d, **example(axis, d)))
    full = dict(enumerate(grids(), 1))
    for k, g in full.items():
        span = g.span
        d = span.sample()
        tables['bands'].append(dict(band=k, x_axis=indices[g.x], z_axis=indices[g.z],
                                    lo=span.lo, hi=span.hi, delta=d, **phases(g, d)))
    return full


def readings(model, g: Grid) -> tuple[Steps, Steps]:
    a, b = model.a, model.b
    return g.movement(a.first, a.second), tuple(model.sign*v for v in g.movement(b.first, b.second))


@dataclass(frozen=True)
class Matches:
    zero_h: Length
    infimum: F
    first: dict[int, Steps]
    bands: tuple[int, ...]


def geometry(entries, full, tables) -> dict[int, Matches]:
    """Check the complete inventory once per geometry, then restore every order."""
    counts = Counter((e.geometry, e.link is not None) for e in entries)
    by_band = defaultdict(Counter)
    spans = {i: g.span for i, g in full.items()}
    same = Axis.at(SINGLE_MARK, F(0))
    require(same == Axis(0, 0), 'failed single-mark control')
    all_zero = next(k for k, g in full.items() if g == Grid(same, same))
    results, seen = {}, {}
    for e in entries:
        key, m = e.geometry, e.model
        if key in seen:
            require(seen[key] == m, 'changed geometry')
            continue
        seen[key] = m
        # The R405 zero-shift allowance uses units of 1/192 µm.
        v = m.bounds.at_shift(ZERO)
        h = Length(v.x, v.z, 192)
        require(h > allowance(MINIMUM_SEARCH), 'uncertified omitted increments')
        matches = {}
        for k, g in full.items():
            a, b = readings(m, g)
            if a == b:
                require(h <= allowance(spans[k].lo), 'match below the R405 bound')
                matches[k] = a
                by_band[k][m.problem, 'position'] += counts[key, True] + counts[key, False]
                by_band[k][m.problem, 'combined'] += counts[key, True]
        require(matches[all_zero] == (0, 0, 0, 0), 'single mark failed')
        first = min(spans[k].lo for k in matches)
        winners = {k: a for k, a in matches.items() if spans[k].lo == first}
        require(first >= 1 and not any(spans[k].contains(first) for k in matches),
                'strict-order control or open endpoint failed')
        results[key] = Matches(h, first, winners, tuple(matches))
        tables['geometry'].append(dict(geometry=key, problem=m.problem, order=e.orientation,
            **ends(m), **length('zero_h', h), inf_um=first, first_bands=vector(winners),
            bands=vector(matches)))
    require(list(results) == list(range(1, 3291)), 'lost geometry')
    for row in tables['bands']:
        for p, mode in product(PROBLEMS, MEASUREMENTS):
            row[p+'_'+mode] = by_band[row['band']][p, mode]
    return results


def wide(entries, full, tables):
    """Every pair of phase arcs at the ¾ µm increment for the R406 example."""
    for e in entries:
        if e.site[0] != 'wide' or e.geometry != 1216:
            continue
        require(e.link and e.orientation == 'both', 'lost signed Wide link')
        for k, g in full.items():
            if not g.span.contains(WIDE):
                continue
            a, b = readings(e.model, g)
            fa, ba = projected(a, WIDE)
            fb, bb = projected(b, WIDE)
            require(fa != fb and ba == bb, 'unexpected Wide reading')
            tables['wide'].append(dict(**records(e), band=k, delta=WIDE, **phases(g, WIDE),
                steps_a=vector(a), steps_b=vector(b), **length('facing_a', fa),
                **length('facing_b', fb), **length('far', ba), **length('gap', fb-fa)))


def summarize(entries, full, costs, tables):
    """Keep a first order once, marking all the scopes and tests where it ties."""
    scopes = defaultdict(set)
    at_two = {k for k, g in full.items() if g.span.contains(F(2))}
    for problem, site, mode, group in groups(entries):
        pool = [e for e in group if mode == 'position' or e.link is not None]
        limit = min((costs[e.geometry].infimum for e in pool), default=None)
        earlier = min((costs[e.geometry].zero_h for e in pool), default=None)
        winners = [e for e in pool if costs[e.geometry].infimum == limit]
        first = {e.number: costs[e.geometry].first for e in winners}
        for e in winners:
            scopes[e.number].add(('all_' if site[0] == 'all' else 'map_')+mode)
        tables['summary'].append(dict(problem=problem, case=site[0], width_mm=site[1],
            measurement=mode, comparisons=len({(e.alert, e.accurate) for e in group}),
            orders=len(group), eligible=len(pool), **length('zero_h', earlier),
            inf_um=limit, attained='no' if winners else 'no link',
            first_maps=len({e.site for e in winners}),
            first_comparisons=len({(e.alert, e.accurate) for e in winners}),
            first_orders=len(winners), first_bands=vector(sorted({k for v in first.values() for k in v})),
            any_motion=sum(any(any(a) for a in f.values()) for f in first.values()),
            zero_motion=sum(any(not any(a) for a in f.values()) for f in first.values()),
            orders_at_two=sum(bool(at_two.intersection(costs[e.geometry].bands)) for e in pool)))
    columns = ('map_position', 'map_combined', 'all_position', 'all_combined')
    for e in entries:
        if e.number not in scopes:
            continue
        result = costs[e.geometry]
        # The steps in a row correspond in order to the listed bands.
        steps = ' | '.join(vector(a) for a in result.first.values())
        tables['ties'].append(dict(**records(e), **ends(e.model), products=vector(e.products),
            **{name: int(name in scopes[e.number]) for name in columns},
            inf_um=result.infimum, first_bands=vector(result.first), steps=steps))


def build(entries):
    tables = defaultdict(list)
    full = patterns(tables)
    costs = geometry(entries, full, tables)
    wide(entries, full, tables)
    summarize(entries, full, costs, tables)
    sizes = dict(axes=19, bands=79, geometry=3290, wide=27, summary=44, ties=2743)
    require({k: len(v) for k, v in tables.items()} == sizes, 'incomplete two-axis inventory')
    return tables


def run(folder: Path):
    tables = build(recover())
    folder.mkdir()
    for name, data in tables.items():
        write_csv(folder/(name+'.csv'), data)
        print(name, len(data))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
