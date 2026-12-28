"""R423. Recover the R422 comparison, including both earlier sign controls."""
from . import ring_gaps_check as previous
from .ring_flight_check import rows
from .ring_gaps_inputs import recover as earlier
from .ring_grid_check import verify_manifest
from .ring_radius import require


def recover():
    verify_manifest('r423', 1104)
    inputs, signs = earlier()
    tables = previous.build(inputs, signs)
    require(len(tables) == 9 and sum(map(len, tables.values())) == 5289, 'R422 inventory')
    for name, data in tables.items():
        for row, saved in zip(data, rows(422, name), strict=True):
            require({k: '' if v is None else str(v) for k, v in row.items()} == saved,
                    'R422 ' + name)
    orders, pairs, _, _ = inputs
    require(len(orders) == 66 and len(pairs) == 7, 'R422 movements')
    require({o['number']: o['circulation_link'] for o in orders if o['circulation_link']}
            == {13285: 76, 16435: 76, 19375: 69}, 'Narrow links')
    return inputs, tables
