"""R417. Recover the shared-center control and all current record identities."""
from . import ring_baseline_check as previous
from .ring_baseline_inputs import recover as earlier
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_radius import require


def recover():
    verify_manifest('r417',970)
    inputs=earlier()
    tables=previous.build(*inputs)
    for name,data in tables.items():
        for row,saved in zip(data,rows(416,name),strict=True):
            require({k:'' if v is None else str(v) for k,v in row.items()}==saved,'R416 '+name)
    require(all(not r['geometries'] for r in tables['results'] if r['kept'] in ('both','difference')),
            'common reference displacement on both sides')
    require(sum(len(r['orders'].split()) for r in tables['geometry'])==56, 'orders')
    return *inputs,tables['geometry']
