"""R435. Reconstruct the complete R434 comparison before imposing an order."""
from . import ring_lag_zero_check as previous
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_lag_zero_inputs import recover as earlier
from .ring_radius import require


def recover():
    """Keep the original map, signed assignments and disjointness certificates."""
    verify_manifest('r435', 1490)
    inputs, certificates, prior = earlier()
    tables = previous.build(inputs, certificates, prior)
    require(len(tables) == 18 and sum(map(len, tables.values())) == 50137, 'R434 inventory')
    for name, records in tables.items():
        for row, saved in zip(records, rows(434, name), strict=True):
            require({k: '' if v is None else str(v) for k, v in row.items()} == saved,
                    'R434 ' + name)
    orders, geometries, _, _ = inputs
    require(len(orders) == 66 and len(geometries) == 7, 'R434 movements')
    require({o['number']: o['circulation_link'] for o in orders if o['circulation_link']}
            == {13285: 76, 16435: 76, 19375: 69}, 'R434 Narrow links')
    require(len(certificates['groups']) == 3344 and len(certificates['by_map']) == 8976,
            'R432 order certificates')
    return inputs, certificates, tables
