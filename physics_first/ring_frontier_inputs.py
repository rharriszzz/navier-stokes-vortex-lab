"""Rebuild the nine R404 tables, including their R402 and R403 controls."""
from collections import defaultdict
from dataclasses import dataclass
from itertools import product

from . import ring_registration_check as previous
from .ring_flight_check import rows
from .ring_frontier import Order, order
from .ring_grid_check import verify_manifest
from .ring_order_inputs import PROBLEMS
from .ring_radius import require
from .ring_registration import length96
from .ring_registration_inputs import recover as earlier
from .ring_separation import ZERO


@dataclass(frozen=True)
class Entry:
    number: int             # one-based row of R404 orders
    geometry: int           # R404 witness id, reused across maps
    site: tuple[str, str]
    alert: int
    accurate: int
    orientation: str
    link: int | None
    products: tuple[str, ...]
    model: Order


def recover() -> list[Entry]:
    verify_manifest('r405', 719)
    tables, results = defaultdict(list), defaultdict(list)
    witnesses, cases = {}, {}
    for case in earlier():
        meta, records, links, banks, prior, movements = case
        key = meta['problem'], meta['case'], meta['width_mm']
        zero = {(r['alert'], r['accurate'], r['order']): r for r in movements['orders']}
        families = {k: tuple(f'{u}/{v}' for u,v,active in banks if k in active) for k in links}
        require(all(families.values()) and key not in cases, 'missing family or duplicate map')
        cases[key] = records, families, zero
        for mode, h, curve, row in previous.analyze(*case, tables, witnesses):
            results[meta['problem'], mode].append((h, curve, row))
    for p, mode in product(PROBLEMS, previous.MEASUREMENTS):
        previous.aggregate(dict(problem=p, measurement=mode), results[p, mode], tables)
    sizes = dict(witnesses=3290, orders=31230, thresholds=16305, contacts=93, subsets=292,
                 levels=95, summary=40, aggregate=22, totals=8)
    require(len(cases) == 20 and {k:len(v) for k,v in tables.items()} == sizes, 'R404 inventory')
    for name, data in tables.items():
        for row, saved in zip(data, rows(404, name), strict=True):
            require({k:'' if v is None else str(v) for k,v in row.items()} == saved, 'R404 '+name)

    result = []
    for n, r in enumerate(tables['orders'], 1):
        p, site = r['problem'], (r['case'], r['width_mm'])
        records, families, zero = cases[p, *site]
        i, j, o, k = r['alert'], r['accurate'], r['order'], r['circulation_link']
        old = zero.pop((i, j, o))
        a, b = records['alert'][i], records['accurate'][j]
        model = order(p, a, b, o)
        bounds = model.bounds
        require(old['circulation_link'] == k and model.weight == r['weight'] and
                witnesses[p, a, b, o] == r['witness'], 'changed signed order')
        for row, name, value in [(r, 'h', bounds.spacing), (r, 'g', bounds.at_spacing(bounds.spacing)),
                                 (old, 'h', bounds.at_shift(ZERO))]:
            require(all(row[key] == v for key, v in length96(name, value).items()),
                    'earlier order limit')
        result.append(Entry(n, r['witness'], site, i, j, o, k, families.get(k, ()), model))
    require(not any(zero for _, _, zero in cases.values()), 'missing orders')
    return result
