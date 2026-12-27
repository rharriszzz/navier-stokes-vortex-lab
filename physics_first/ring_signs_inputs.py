"""Recover the complete R420 comparison and its earlier common numerical assignments."""
from . import ring_coupling_check as previous
from .ring_coupling_inputs import recover as earlier
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_radius import require


def recover():
    verify_manifest('r421', 1054)
    inputs = earlier()
    tables = previous.build(*inputs)
    require(len(tables) == 7 and sum(map(len, tables.values())) == 1660, 'R420 inventory')
    for name, data in tables.items():
        for row, saved in zip(data, rows(420, name), strict=True):
            require({k: '' if v is None else str(v) for k, v in row.items()} == saved,
                    'R420 '+name)
    require(len(inputs[0]) == 66 and len(inputs[1]) == 7, 'direction matches')
    require({r['number'] for r in inputs[0] if r['circulation_link']} == {13285, 16435, 19375},
            'Narrow orders')
    return inputs, tables
