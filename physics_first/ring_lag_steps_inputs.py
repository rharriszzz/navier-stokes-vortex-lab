"""R432. Restore the known-edge records and their numerical controls."""
from . import ring_lag_edges_check as previous
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_lag_edges_inputs import recover as earlier
from .ring_radius import require


def recover():
    """Check the entire chain before using the seven surviving geometries."""
    verify_manifest('r432', 1381)
    inputs, prior = earlier()
    tables = previous.build(inputs, prior)
    require(len(tables) == 15 and sum(map(len, tables.values())) == 35743, 'R431 inventory')
    for name, records in tables.items():
        for row, saved in zip(records, rows(431, name), strict=True):
            require({k: '' if v is None else str(v) for k, v in row.items()} == saved,
                    'R431 ' + name)
    orders, pairs, _, _ = inputs
    require(len(orders) == 66 and len(pairs) == 7, 'R431 movements')
    require({o['number']: o['circulation_link'] for o in orders if o['circulation_link']}
            == {13285: 76, 16435: 76, 19375: 69}, 'R431 Narrow links')
    return inputs, tables
