"""R430. Rebuild the complete R429 comparison before conditioning on a report."""
from . import ring_lag_band_check as previous
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_lag_band_inputs import recover as earlier
from .ring_radius import require


def recover():
    """Keep all previous identities, decisions and signed numerical assignments."""
    verify_manifest('r430', 1316)
    inputs, prior = earlier()
    tables = previous.build(inputs, prior)
    require(len(tables) == 13 and sum(map(len, tables.values())) == 24979, 'R429 inventory')
    for name, records in tables.items():
        for row, saved in zip(records, rows(429, name), strict=True):
            require({k: '' if v is None else str(v) for k, v in row.items()} == saved,
                    'R429 ' + name)
    orders, pairs, _, _ = inputs
    require(len(orders) == 66 and len(pairs) == 7, 'R429 movements')
    require({o['number']: o['circulation_link'] for o in orders if o['circulation_link']}
            == {13285: 76, 16435: 76, 19375: 69}, 'R429 Narrow links')
    return inputs, tables
