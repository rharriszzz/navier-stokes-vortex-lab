"""R427. Rebuild every R426 record before choosing counts in advance."""
from . import ring_lag_arc_check as previous
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_lag_arc_inputs import recover as earlier
from .ring_radius import require


def recover():
    verify_manifest('r427', 1222)
    inputs, prior = earlier()
    tables = previous.build(inputs, prior)
    require(len(tables) == 13 and sum(map(len, tables.values())) == 44371, 'R426 inventory')
    for name, records in tables.items():
        for row, saved in zip(records, rows(426, name), strict=True):
            require({k: '' if v is None else str(v) for k, v in row.items()} == saved,
                    'R426 ' + name)
    orders, pairs, _, _ = inputs
    require(len(orders) == 66 and len(pairs) == 7, 'R426 movements')
    require({o['number']: o['circulation_link'] for o in orders if o['circulation_link']}
            == {13285: 76, 16435: 76, 19375: 69}, 'R426 Narrow links')
    return inputs, tables
