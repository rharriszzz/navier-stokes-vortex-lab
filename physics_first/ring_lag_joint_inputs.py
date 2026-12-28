"""R428. Recover all mark assignments, numerical controls and R427 choices."""
from . import ring_lag_plan_check as previous
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_lag_plan_inputs import recover as earlier
from .ring_radius import require


def recover():
    verify_manifest('r428', 1254)
    inputs, prior = earlier()
    tables = previous.build(inputs, prior)
    require(len(tables) == 13 and sum(map(len, tables.values())) == 25039, 'R427 inventory')
    for name, records in tables.items():
        for row, saved in zip(records, rows(427, name), strict=True):
            require({k: '' if v is None else str(v) for k, v in row.items()} == saved,
                    'R427 ' + name)
    orders, pairs, _, _ = inputs
    require(len(orders) == 66 and len(pairs) == 7, 'R427 movements')
    require({o['number']: o['circulation_link'] for o in orders if o['circulation_link']}
            == {13285: 76, 16435: 76, 19375: 69}, 'R427 Narrow links')
    return inputs, tables
