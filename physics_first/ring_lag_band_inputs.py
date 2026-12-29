"""R429. Restore the R428 calculation, including its signed and numerical controls."""
from . import ring_lag_joint_check as previous
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_lag_joint_inputs import recover as earlier
from .ring_radius import require


def recover():
    """Check the chained archives before making any new recording decision."""
    verify_manifest('r429', 1285)
    inputs, prior = earlier()
    tables = previous.build(inputs, prior)
    require(len(tables) == 13 and sum(map(len, tables.values())) == 19711, 'R428 inventory')
    for name, records in tables.items():
        for row, saved in zip(records, rows(428, name), strict=True):
            require({k: '' if v is None else str(v) for k, v in row.items()} == saved,
                    'R428 ' + name)
    orders, pairs, _, _ = inputs
    require(len(orders) == 66 and len(pairs) == 7, 'R428 movements')
    require({o['number']: o['circulation_link'] for o in orders if o['circulation_link']}
            == {13285: 76, 16435: 76, 19375: 69}, 'R428 Narrow links')
    return inputs, tables
