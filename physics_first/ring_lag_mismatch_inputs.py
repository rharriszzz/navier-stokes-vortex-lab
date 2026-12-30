"""R433. Recover all R432 records before relaxing the equal-step assumption."""
from . import ring_lag_steps_check as previous
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_lag_steps_inputs import recover as earlier
from .ring_radius import require


def recover():
    """Retain the full numerical chain, all orders, controls and joint products."""
    verify_manifest('r433', 1416)
    inputs, prior = earlier()
    tables = previous.build(inputs, prior)
    require(len(tables) == 16 and sum(map(len, tables.values())) == 17374, 'R432 inventory')
    for name, records in tables.items():
        for row, saved in zip(records, rows(432, name), strict=True):
            require({k: '' if v is None else str(v) for k, v in row.items()} == saved,
                    'R432 ' + name)
    orders, pairs, _, _ = inputs
    require(len(orders) == 66 and len(pairs) == 7, 'R432 movements')
    require({o['number']: o['circulation_link'] for o in orders if o['circulation_link']}
            == {13285: 76, 16435: 76, 19375: 69}, 'R432 Narrow links')
    return inputs, tables
