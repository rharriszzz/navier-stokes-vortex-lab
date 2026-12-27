"""Recover all seven R417 tables, including the endpoints and saved paths."""
from . import ring_unequal_check as previous
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_radius import require
from .ring_unequal_inputs import recover as earlier


def recover():
    verify_manifest('r418', 991)
    sources = earlier()
    tables = previous.build(*sources)
    require(len(tables) == 7 and sum(map(len, tables.values())) == 2052, 'R417 counts')
    for name, data in tables.items():
        for row, saved in zip(data, rows(417, name), strict=True):
            require({k: '' if v is None else str(v) for k, v in row.items()} == saved, 'R417 ' + name)
    return *sources, tables
