"""Recover R412, including the 66 cases with all observed directions in common."""
from . import ring_anchors_check as previous
from .ring_anchors_inputs import comparison, groups, recover as earlier
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_radius import require


def recover():
    verify_manifest('r413', 888)
    inputs = earlier()
    entries, signs = inputs[:2]
    tables = previous.build(*inputs)
    for name, data in tables.items():
        for row, saved in zip(data, rows(412, name), strict=True):
            require({k: '' if v is None else str(v) for k, v in row.items()} == saved, 'R412 '+name)
    previous_orders = {r['number'] for r in tables['residuals']}
    require({e.number for e in entries if signs[e.geometry]} == previous_orders
            and len(previous_orders) == 66, 'sign filter')
    require(not any(r['any_orders'] for r in tables['summary'] if r['report'] == 'three'),
            'shared grid control')
    return entries, signs, tables['summary']
