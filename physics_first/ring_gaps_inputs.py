"""R422. Verify the signed-offset study and its common numerical assignments."""
from . import ring_signs_check as previous
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_radius import require
from .ring_signs_inputs import recover as earlier


def recover():
    verify_manifest('r422', 1078)
    inputs, coupling = earlier()
    tables = previous.build(inputs, coupling)
    require(len(tables) == 7 and sum(map(len, tables.values())) == 8458, 'R421 inventory')
    for name, data in tables.items():
        for row, saved in zip(data, rows(421, name), strict=True):
            require({k: '' if v is None else str(v) for k, v in row.items()} == saved,
                    'R421 ' + name)
    orders, pairs, _, _ = inputs
    require(len(orders) == 66 and len(pairs) == 7, 'R421 movements')
    require({o['number']: o['circulation_link'] for o in orders if o['circulation_link']}
            == {13285: 76, 16435: 76, 19375: 69}, 'Narrow links')
    return inputs, tables
