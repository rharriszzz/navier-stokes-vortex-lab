"""R431. Rebuild the signed and positional records before changing either edge."""
from . import ring_lag_report_check as previous
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_lag_report_inputs import recover as earlier
from .ring_radius import require


def recover():
    """Verify every field of the symmetric calibration and the chained controls."""
    verify_manifest('r431', 1346)
    inputs, prior = earlier()
    tables = previous.build(inputs, prior)
    require(len(tables) == 12 and sum(map(len, tables.values())) == 27128, 'R430 inventory')
    for name, records in tables.items():
        for row, saved in zip(records, rows(430, name), strict=True):
            require({k: '' if v is None else str(v) for k, v in row.items()} == saved,
                    'R430 ' + name)
    orders, pairs, _, _ = inputs
    require(len(orders) == 66 and len(pairs) == 7, 'R430 movements')
    require({o['number']: o['circulation_link'] for o in orders if o['circulation_link']}
            == {13285: 76, 16435: 76, 19375: 69}, 'R430 Narrow links')
    return inputs, tables
