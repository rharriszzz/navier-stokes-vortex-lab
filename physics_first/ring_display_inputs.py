"""Rebuild the R408 archive before testing the two final precisions."""
from collections import defaultdict

from . import ring_clearance_check as previous
from .ring_clearance import CUTOFF, ERROR, scaled
from .ring_clearance_inputs import comparison, groups, recover as earlier
from .ring_display import DIGITS, unit
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_radius import require
from .ring_rounding import Length


def value(row, name):
    return Length(*(int(row[name+t]) for t in ('_x', '_z', '_den')))


def recover():
    verify_manifest('r409', 803)
    entries = earlier()
    tables = previous.build(entries)
    for name, data in tables.items():
        for row, saved in zip(data, rows(408, name), strict=True):
            require({k: '' if v is None else str(v) for k, v in row.items()} == saved, 'R408 '+name)
    shapes = defaultdict(list)
    for e in entries:
        shapes[e.geometry].append(e)
    possible = {}
    for row in tables['geometry']:
        key = int(row['geometry'])
        true = value(row, 'unit')
        lower = true-scaled(ERROR, CUTOFF)
        require(lower > unit(1), 'small-step lower bound')
        # The R408 infimum is excluded even at equality.
        possible[key] = tuple(n for n in DIGITS if value(row, 'infimum') < unit(n))
    require(set(possible) == set(shapes) and len(shapes) == 3290, 'geometry inventory')
    return entries, shapes, possible
