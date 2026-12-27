"""Rebuild R410 and retain its all-direction and empty-selection controls."""
from . import ring_arrows_check as previous
from .ring_arrows_inputs import comparison, groups, recover as earlier
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_radius import require


def recover():
    verify_manifest('r411', 844)
    inputs = earlier()
    tables = previous.build(*inputs)
    for name, data in tables.items():
        for row, saved in zip(data, rows(410, name), strict=True):
            require({k: '' if v is None else str(v) for k, v in row.items()} == saved, 'R410 '+name)
    signs = {r['geometry']: not r['different'] for r in tables['geometry']}
    cases = {r['number'] for r in tables['examples'] if r['all_signs']}
    entries = inputs[0]
    require(len(cases) == 66 and {e.number for e in entries if signs[e.geometry]} == cases,
            'lost full direction order')
    controls = {(r['problem'], r['case'], r['width_mm'], r['measurement'], int(bool(r['mask']))): r
                for r in tables['summary'] if r['readout'] == 'directions' and r['mask'] in (0, 15)}
    require(len(controls) == 88, 'missing R410 controls')
    return entries, signs, controls
