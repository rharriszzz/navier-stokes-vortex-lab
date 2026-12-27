"""R411 controls and all exact phase ranges for a 1.5 µm vertical cutoff."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path

from .ring_components import choices
from .ring_frontier_check import records
from .ring_movements_check import vector
from .ring_radius import require
from .ring_thresholds import write_csv
from .ring_vertical import (FINE, LAYOUTS, REGIONS, RULES, STATES, TRUE, compatible, flags,
                            initial_limit, outcomes, region_index, route, state)
from .ring_vertical_inputs import comparison, groups, recover


def intervals(tables):
    """Through ⅔ all offsets act like the true coordinates. Split above it."""
    zones = {}
    for rule in RULES:
        for i, piece in enumerate(REGIONS, 1):
            d = piece.sample
            zero, = outcomes(d, rule, F(0))
            seen = []
            for axis in choices(d):
                code = state(axis, d, rule)
                lo, hi = axis.arc(d)
                require(code in STATES and (d > FINE or code == TRUE), 'vertical flag inventory')
                require(state(choices(d, axis.sample(d))[0], d, rule) == code, 'phase example')
                key = len(tables['phases'])+1
                seen.append((key, code))
                tables['phases'].append(dict(cell=key, rule=rule, region=i,
                    lo=piece.lo, hi=piece.hi, left=int(piece.left), right=int(piece.right),
                    pattern='any' if i == 1 else f'{axis.negative} {axis.positive}',
                    code=code, zero=int(axis == choices(d, F(0))[0]), delta=d,
                    z_lower=lo, z_upper=hi, z_phase=axis.sample(d)))
            codes = outcomes(d, rule)
            require(zero in codes and set(codes) == {v for _, v in seen}, 'missing state')
            zones[rule, i] = (codes, zero, vector(n for n, _ in seen))
    return zones


def geometry(entries, signs, tables):
    options = {}
    for e in entries:
        t = e.geometry
        if t in options:
            continue
        pair = comparison(e)
        a, b = route(pair.i, pair.j), route(pair.k, pair.l)
        choices_t = {s: compatible(pair, s) for s in LAYOUTS}
        require(set(choices_t['separate']) <= set(choices_t['either']), 'separate flags lost a match')
        require(all('000' in choices_t[s] for s in LAYOUTS), 'all-clear control')
        if signs[t]:
            require(TRUE not in choices_t['either'], 'R410 distance control')
        row = dict(geometry=t, start_a=pair.i, end_a=pair.j, start_b=pair.k, end_b=pair.l,
                   routes_a=vector(a), routes_b=vector(b), signs_agree=int(signs[t]),
                   either=vector(choices_t['either']), separate=vector(choices_t['separate']))
        tables['geometry'].append(row)
        options[t] = choices_t
    return options


def counts(items, prefix=''):
    return {prefix+'orders': len(items),
            prefix+'comparisons': len({(e.alert, e.accurate) for e in items})}


def tested(meta, eligibility, pool, matches, rule, zones, tables):
    overall = set()
    enable, safe, zero_safe = [], [], []
    for i in range(1, len(REGIONS)+1):
        codes, zero, cells = zones[rule, i]
        any_phase = set.union(*(matches[c] for c in codes))
        every = set.intersection(*(matches[c] for c in codes))
        fixed = matches[zero]
        require(every <= fixed <= any_phase, 'phase inclusions')
        overall.update(any_phase)
        enable.append(bool(any_phase))
        if not any_phase:
            safe.append(i)
        if not fixed:
            zero_safe.append(i)
        example = min((e.number for e in any_phase), default=None)
        tables['profile'].append(dict(**meta, rule=rule, region=i, cells=cells,
            codes=vector(codes), zero_code=zero, **counts(any_phase, 'any_'), **counts(every, 'every_'),
            **counts(fixed, 'zero_'), example_order=example))
    limit, incl = initial_limit(enable)
    zero_limit, zero_incl = initial_limit([i not in zero_safe for i in range(1, len(REGIONS)+1)])
    tables['summary'].append(dict(**meta, rule=rule, **counts(eligibility, 'eligible_'),
        **counts(pool, 'before_'), **counts(matches[TRUE], 'true_'), **counts(overall, 'any_'),
        status='no link' if not eligibility else ('match' if overall else 'separated'),
        safe_regions=vector(safe) if eligibility else '', zero_safe_regions=vector(zero_safe) if eligibility else '',
        limit=limit if eligibility else None, included=int(incl) if eligibility else None,
        zero_limit=zero_limit if eligibility else None, zero_included=int(zero_incl) if eligibility else None))


def summarize(entries, signs, earlier, options, zones, tables):
    for p, site, mode, group in groups(entries):
        eligible = [e for e in group if mode == 'position' or e.link is not None]
        for keep in (0, 1):
            pool = [e for e in eligible if not keep or signs[e.geometry]]
            previous = earlier[p, *site, mode, keep]
            require(all(v == previous[k] for k, v in counts(pool).items()), 'R410 sign control')
            for layout in LAYOUTS:
                meta = dict(problem=p, case=site[0], width_mm=site[1], measurement=mode,
                            keep_signs=keep, layout=layout)
                matches = {s: set() for s in STATES}
                for e in pool:
                    for code in options[e.geometry][layout]:
                        matches[code].add(e)
                for code, found in matches.items():
                    example = min((e.number for e in found), default=None)
                    tables['states'].append(dict(**meta, code=code, **counts(found),
                        maps=len({e.site for e in found}), example_order=example))
                for rule in RULES:
                    tested(meta, eligible, pool, matches, rule, zones, tables)


def details(entries, signs, options, tables):
    for e in entries:
        if not signs[e.geometry]:
            continue
        info = options[e.geometry]
        tables['residuals'].append(dict(**records(e), products=vector(e.products),
            either=vector(info['either']), separate=vector(info['separate'])))
    e, = [r for r in entries if r.number == 13285]
    p = comparison(e)
    require(p == (15, 23, 0, 23) and e.link, 'Narrow order')
    for d in (F(1, 2), FINE, F(7, 10), F(3, 4), F(4, 5), F(1)):
        for z in sorted({F(0), *(a.sample(d) for a in choices(d))}):
            axis, = choices(d, z)
            a, b = route(p.i, p.j), route(p.k, p.l)
            lengths = (F(0), axis.negative*d, axis.positive*d, (axis.negative+axis.positive)*d)
            for rule in RULES:
                code = state(axis, d, rule)
                for layout in LAYOUTS:
                    u, v = flags(a, code, layout), flags(b, code, layout)
                    require((u == v) == (code in options[e.geometry][layout]), 'Narrow flags')
                    tables['narrow'].append(dict(delta=d, z_phase=z, rule=rule, layout=layout,
                        region=region_index(d), minus=axis.negative, plus=axis.positive, code=code,
                        facing_a=lengths[a[0]], far_a=lengths[a[1]], facing_b=lengths[b[0]],
                        far_b=lengths[b[1]], flags_a=u, flags_b=v, matched=int(u == v)))


def build(entries, signs, earlier):
    tables = defaultdict(list)
    zones = intervals(tables)
    options = geometry(entries, signs, tables)
    summarize(entries, signs, earlier, options, zones, tables)
    details(entries, signs, options, tables)
    require({k: len(v) for k, v in tables.items()} == dict(phases=22, geometry=3290, states=704,
            profile=1760, summary=352, residuals=66, narrow=56), "R411 table inventory")
    return tables


def run(folder: Path):
    tables = build(*recover())
    folder.mkdir()
    for name, data in tables.items():
        write_csv(folder/(name+'.csv'), data)
        print(name, len(data))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
