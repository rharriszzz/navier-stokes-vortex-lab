"""R438. Check the reader in all 88 selections, including unsupported signed links.

Use the independent parser of the documented command examples. The raw
graphs, absolute marks, scope, order list and every witness are checked
against the actual text returned by the public reader.
"""
from collections import Counter
from fractions import Fraction as F

from physics_first.ring_lag_reference_query import Target, calibration, query
from tests.check_ring_lag_reference_examples import PREFIX, inspect
from tests.ring_lag_zero_reader import arguments
from tests.test_ring_lag_reference_archive import (
    COUNTS, archived, epsilon, group, model, radius, readings, rows, scope,
)


def reader(part, total):
    counts = Counter()
    samples = group('summary', model)
    for index, (name, (history, k, t)) in enumerate(archived().items()):
        if index % total != part:
            continue
        h, r, c, e = tuple(map(arguments, history)), radius(name), readings(name), epsilon(name)
        items = [F(row['beta']) for row in samples[name, 'fixed']]
        prefix = PREFIX.strip()+' --scenario '+name+' --support --paths'
        for b in items:
            lines = calibration(h, k, r, c, e, b, support=True, paths=True)
            inspect(prefix+f' --calibration --beta {b}', '\n'.join(lines), counts)
            counts['calibrations'] += 1
        for site in rows('scopes'):
            problem, loc, measurement, horizontal = scope(site)
            overall = loc[0] == 'all'
            where = None if overall else (loc[0], F(loc[1]))
            limit = 66 if overall and problem == 'pairs' else 0
            options = (prefix+f' --ids --problem {problem} --measurement {measurement}'
                       f' --horizontal {horizontal} --limit {limit}')
            if where:
                options += f' --map {where[0]} {where[1]}'
            for j, choice in enumerate(COUNTS):
                # All sampled β overall. Cycle through β by site and choice,
                # retaining the complete continuum in every individual query.
                subset = items if overall else [items[(int(site['scope'])+j) % len(items)]]
                for b in subset:
                    lines = query(h, k, r, c, Target(*t), e, b, ids=True, problem=problem,
                        measurement=measurement, horizontal=horizontal, site=where, choice=choice,
                        limit=limit, support=True, paths=True)
                    inspect(options+f' --counts {choice} --beta {b}', '\n'.join(lines), counts)
                    counts['queries'] += 1
    return counts
