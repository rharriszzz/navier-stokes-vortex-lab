"""R434. Recover the full R433 comparison on the original maps."""
from . import ring_lag_mismatch_check as previous
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_lag_mismatch_inputs import recover as earlier
from .ring_radius import require


def recover():
    """Retain the common numerical assignments and all R432 order certificates."""
    verify_manifest('r434', 1452)
    inputs, certificates = earlier()
    tables = previous.build(inputs, certificates)
    require(len(tables) == 16 and sum(map(len, tables.values())) == 15029, 'R433 inventory')
    for name, records in tables.items():
        for row, saved in zip(records, rows(433, name), strict=True):
            require({k: '' if v is None else str(v) for k, v in row.items()} == saved,
                    'R433 ' + name)
    orders, pairs, _, _ = inputs
    require(len(orders) == 66 and len(pairs) == 7, 'R433 movements')
    require({o['number']: o['circulation_link'] for o in orders if o['circulation_link']}
            == {13285: 76, 16435: 76, 19375: 69}, 'R433 Narrow links')
    return inputs, certificates, tables
