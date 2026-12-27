"""Recover the R419 record and recheck the two zero-uncertainty controls."""
from . import ring_lag_check as previous
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_lag_inputs import recover as earlier
from .ring_radius import require


def recover():
    verify_manifest('r420', 1033)
    inputs = earlier()
    tables = previous.build(*inputs)
    require(len(tables) == 8 and sum(map(len, tables.values())) == 5479, 'R419 inventory')
    for name, data in tables.items():
        for row, saved in zip(data, rows(419, name), strict=True):
            require({k: '' if v is None else str(v) for k, v in row.items()} == saved,
                    'R419 ' + name)

    # At zero relative phase the same shift changes both starting counts equally.
    # At zero shift even the two independent phases leave a different count.
    for n, source in ((416, rows(416, 'results')), (419, tables['results'])):
        checked = [r for r in source if r['kept'] in ('both', 'difference')]
        require(checked and all(not r['geometries'] for r in checked), f'R{n} starts')
    require({r['number'] for r in inputs[0] if r['circulation_link']} == {13285, 16435, 19375},
            'Narrow links')
    return inputs
