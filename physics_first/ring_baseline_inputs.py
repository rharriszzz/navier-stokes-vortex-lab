"""R416. Retain R415 membership, initial positions and earlier controls."""
from . import ring_origin_check as previous
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_origin_inputs import recover as earlier
from .ring_radius import require


def recover():
    verify_manifest('r416',950)
    inputs = earlier()
    tables = previous.build(*inputs)
    for name,data in tables.items():
        for row,saved in zip(data,rows(415,name),strict=True):
            require({k:'' if v is None else str(v) for k,v in row.items()}==saved,'R415 '+name)
    orders, _, summary = inputs
    require(len(orders)==56 and len(summary)==88, 'R414 groups')
    members = {(r['number'],r['measurement'],r['horizontal']) for r in tables['membership']}
    expected = {(o['number'],m,h) for o in orders for m in ('position','combined')
                for h in ('known','hidden') if (m=='position' or o['circulation_link'] is not None)
                and (h=='hidden' or o['known_x'])}
    require(members==expected and len(members)==98,'R415 members')
    return orders, summary
