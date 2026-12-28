"""R426. Recover all R425 tables before allowing two lags in one calibration arc."""
from . import ring_exact_lag_check as previous
from .ring_exact_lag_inputs import recover as earlier
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_radius import require


def recover():
    verify_manifest('r426', 1189)
    inputs, signs = earlier()
    tables = previous.build(inputs, signs)
    require(len(tables) == 11 and sum(map(len, tables.values())) == 49530, 'R425 inventory')
    for name, records in tables.items():
        for row, saved in zip(records, rows(425, name), strict=True):
            require({k: '' if v is None else str(v) for k, v in row.items()} == saved,
                    'R425 ' + name)
    orders, pairs, _, _ = inputs
    require(len(orders) == 66 and len(pairs) == 7, 'R425 movements')
    require({o['number']: o['circulation_link'] for o in orders if o['circulation_link']}
            == {13285: 76, 16435: 76, 19375: 69}, 'R425 Narrow links')
    return inputs, tables
