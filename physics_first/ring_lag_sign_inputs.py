"""R424. Recover the full interval comparison before restricting either lag."""
from . import ring_intervals_check as previous
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_intervals_inputs import recover as earlier
from .ring_radius import require


def recover():
    verify_manifest('r424', 1130)
    inputs, gaps = earlier()
    tables = previous.build(inputs, gaps)
    require(len(tables) == 9 and sum(map(len, tables.values())) == 5172, 'R423 inventory')
    for name, records in tables.items():
        for row, saved in zip(records, rows(423, name), strict=True):
            require({k: '' if v is None else str(v) for k, v in row.items()} == saved,
                    'R423 ' + name)
    orders, pairs, _, _ = inputs
    require(len(orders) == 66 and len(pairs) == 7, 'R423 movements')
    require({o['number']: o['circulation_link'] for o in orders if o['circulation_link']}
            == {13285: 76, 16435: 76, 19375: 69}, 'R423 Narrow links')
    return inputs, tables
