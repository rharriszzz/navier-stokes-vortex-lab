"""Recover the R402 contacts and all nine R403 tables before shifting the reference."""
from collections import defaultdict
from itertools import product

from . import ring_movements_check as previous
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_movements_inputs import recover as earlier
from .ring_order_inputs import PROBLEMS
from .ring_radius import require


def recover():
    verify_manifest('r404', 696)
    tables, results, support = defaultdict(list), defaultdict(list), defaultdict(list)
    cases = []
    for meta, records, links, banks, prior in earlier():
        cases.append((meta, records, links, banks, prior))
        for mode, h12, row in previous.analyze(meta, records, links, banks, prior, tables, support):
            results[meta['problem'], mode].append((h12, row))
    for (p, mode, binding), items in sorted(support.items()):
        h, i, j, order, _ = min(items)
        tables['support'].append(dict(problem=p, measurement=mode, binding=binding, orders=len(items),
            need_interior=sum(not r[-1] for r in items), **previous.length('h', h),
            at_minimum=sum(r[0] == h for r in items), alert=i, accurate=j, order=order))
    for p, mode in product(PROBLEMS, previous.MEASUREMENTS):
        tables['totals'].append(previous.totals(dict(problem=p, measurement=mode), results[p, mode]))
    sizes = dict(orders=31230, thresholds=16305, prior=93, contacts=94, bounds=97,
                 search=57, summary=40, support=10, totals=4)
    require({k:len(v) for k,v in tables.items()} == sizes, 'R403 inventory')
    by_site = defaultdict(lambda: defaultdict(list))
    for name, data in tables.items():
        for row, saved in zip(data, rows(403, name), strict=True):
            require({k:'' if v is None else str(v) for k,v in row.items()} == saved, 'R403 '+name)
            if name in ('orders', 'thresholds', 'summary'):
                by_site[row['problem'], row['case'], row['width_mm']][name].append(row)
    require(len(by_site) == len(cases) == 20, 'missing map')
    for meta, records, links, banks, prior in cases:
        key = meta['problem'], meta['case'], meta['width_mm']
        yield meta, records, links, banks, prior, by_site.pop(key)
    require(not by_site, 'unused R403 map')
