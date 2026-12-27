"""Recover all R402 records, assignments and exclusions before testing two readings."""
from collections import defaultdict
from itertools import product

from . import ring_reuse_check as previous
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_order_inputs import PROBLEMS
from .ring_radius import require
from .ring_reuse_inputs import recover as earlier
from .ring_separation import Projection


def limit(row, name):
    """Return twelve times the physical R402 length, including reduced fractions."""
    d = row[name+'_den']
    if d is None:
        return None
    require(d > 0 and 24 % d == 0, 'invalid earlier scale')
    return Projection(row[name+'_x']*(24//d), row[name+'_z']*(24//d))


def recover():
    verify_manifest('r403', 673)
    tables, results, groups = defaultdict(list), defaultdict(list), defaultdict(list)
    cases = []
    for meta, records, links, banks, prior in earlier():
        cases.append((meta, records, links, banks))
        for mode, h12, row in previous.analyze(meta, records, links, banks, prior, tables, groups):
            results[meta['problem'], mode].append((h12, row))
    tables['support'] = list(previous.support(groups))
    for p, mode in product(PROBLEMS, previous.MEASUREMENTS):
        meta = dict(problem=p, measurement=mode)
        tables['totals'].append(previous.totals(meta, results[p, mode]))
    sizes = dict(thresholds=16305, prior=205, contacts=93, compatibility=98,
                 bounds=106, summary=40, support=12, totals=4)
    require({k:len(v) for k,v in tables.items()} == sizes, 'R402 inventory')
    by_site = defaultdict(lambda: defaultdict(list))
    for name, data in tables.items():
        for row, saved in zip(data, rows(402, name), strict=True):
            require({k: '' if v is None else str(v) for k,v in row.items()} == saved,
                    'R402 '+name)
            if name in ('thresholds', 'contacts', 'summary'):
                by_site[row['problem'], row['case'], row['width_mm']][name].append(row)
    require(len(cases) == len(by_site) == 20, 'missing map')
    for meta, records, links, banks in cases:
        key = meta['problem'], meta['case'], meta['width_mm']
        yield meta, records, links, banks, by_site.pop(key)
    require(not by_site, 'unused R402 map')
