"""Recover the seven R409 tables and the exact intervals for every tenths match."""
from . import ring_display_check as previous
from .ring_clearance_inputs import comparison, groups
from .ring_display_inputs import recover as earlier
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_radius import require


def recover():
    verify_manifest('r410', 824)
    earlier_inputs = earlier()
    entries = earlier_inputs[0]
    tables = previous.build(*earlier_inputs)
    for name, data in tables.items():
        for row, saved in zip(data, rows(409, name), strict=True):
            require({k: '' if v is None else str(v) for k, v in row.items()} == saved, 'R409 '+name)
    windows = {r['window']: r for r in tables['windows']}
    hits = {}
    for row in tables['orders']:
        ids = tuple(map(int, row['windows'].split()))
        require(row['digits'] == 1 and row['matched'] == int(bool(ids)), 'display decision')
        require(all(windows[i]['geometry'] == row['geometry'] for i in ids), 'window geometry')
        if ids:
            hits[row['number']] = ids
    require({n for ids in hits.values() for n in ids} == set(windows), 'lost window')
    require(all(row['matched_orders'] == 0 for row in tables['summary'] if row['digits'] == 2),
            'unexpected hundredths match')
    return entries, hits, windows, tables['summary']
