"""Recover the unchanged R401 comparisons and their earlier controls."""
from collections import defaultdict
from itertools import product

from . import ring_contact_check as previous
from .ring_contact_inputs import inputs
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_order_inputs import PROBLEMS
from .ring_radius import require
from .ring_separation import Projection


def limit(row: dict, name: str) -> Projection | None:
    """Convert an R401 bound from four to twelve times its physical length."""
    x, z = row[name+'_x'], row[name+'_z']
    return None if x is None else Projection(3*x, 3*z)


def recover():
    verify_manifest('r402', 652)
    cases = inputs()  # R395 groups, R397–R399 shared terms, R400 positions and gaps.
    tables, results = defaultdict(list), defaultdict(list)
    for meta, records, links, banks in cases:
        for mode, h4, row in previous.analyze(meta, records, links, banks, tables):
            results[meta['problem'], mode].append((h4, row))
    for p, mode in product(PROBLEMS, previous.MEASUREMENTS):
        meta = dict(problem=p, measurement=mode)
        tables['totals'].append(previous.totals(meta, results[p, mode]))
    counts = dict(thresholds=16305, contacts=205, bounds=97, summary=40, totals=4)
    require({k: len(v) for k, v in tables.items()} == counts, 'R401 inventory')
    by_map = defaultdict(lambda: defaultdict(list))
    for name, values in tables.items():
        for row, saved in zip(values, rows(401, name), strict=True):
            require({k: '' if v is None else str(v) for k, v in row.items()} == saved,
                    'R401 '+name)
            if name in ('thresholds', 'contacts', 'summary'):
                by_map[row['problem'], row['case'], row['width_mm']][name].append(row)
    require(len(by_map) == len(cases) == 20, 'missing R401 map')
    for meta, records, links, banks in cases:
        site = meta['problem'], meta['case'], meta['width_mm']
        yield meta, records, links, banks, by_map.pop(site)
    require(not by_map, 'unused R401 map')
