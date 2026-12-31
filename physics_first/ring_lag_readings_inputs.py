"""R436. Rebuild the ordered calibration comparison on the original maps."""
from . import ring_lag_sequence_check as previous
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_lag_sequence_inputs import recover as earlier
from .ring_radius import require


def recover():
    """Check every field before adding any independent readings of the zero."""
    verify_manifest('r436', 1531)
    inputs, certificates, prior = earlier()
    tables = previous.build(inputs, certificates, prior)
    require(len(tables) == 20 and sum(map(len, tables.values())) == 60671, 'R435 inventory')
    for name, records in tables.items():
        for row, saved in zip(records, rows(435, name), strict=True):
            require({k: '' if v is None else str(v) for k, v in row.items()} == saved,
                    'R435 ' + name)
    orders, geometries, _, _ = inputs
    require(len(orders) == 66 and len(geometries) == 7, 'R435 movements')
    require({o['number']: o['circulation_link'] for o in orders if o['circulation_link']}
            == {13285: 76, 16435: 76, 19375: 69}, 'R435 Narrow links')
    require(len(certificates['groups']) == 3344 and len(certificates['by_map']) == 8976,
            'R432 order certificates')
    return inputs, certificates, tables
