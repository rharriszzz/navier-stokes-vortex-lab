"""R425. Recover every R424 record before comparing common offsets with common signs."""
from . import ring_lag_sign_check as previous
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_lag_sign_inputs import recover as earlier
from .ring_radius import require


def recover():
    verify_manifest('r425', 1157)
    inputs, intervals = earlier()
    tables = previous.build(inputs, intervals)
    require(len(tables) == 10 and sum(map(len, tables.values())) == 21008, 'R424 inventory')
    for name, records in tables.items():
        for row, saved in zip(records, rows(424, name), strict=True):
            require({k: '' if v is None else str(v) for k, v in row.items()} == saved,
                    'R424 ' + name)
    orders, pairs, _, _ = inputs
    require(len(orders) == 66 and len(pairs) == 7, 'R424 movements')
    require({o['number']: o['circulation_link'] for o in orders if o['circulation_link']}
            == {13285: 76, 16435: 76, 19375: 69}, 'R424 Narrow links')
    return inputs, tables
