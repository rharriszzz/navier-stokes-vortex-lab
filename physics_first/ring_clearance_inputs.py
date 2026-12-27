"""Rebuild all R407 tables before testing small differences between readings."""
from . import ring_components_check as previous
from .ring_clearance import Comparison
from .ring_components_inputs import Entry, groups, recover as earlier
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_radius import require


def comparison(e: Entry) -> Comparison:
    m = e.model
    a, b = m.a, m.b
    k, l = (b.first, b.second) if m.sign == 1 else (b.second, b.first)
    require(m.sign == (1 if e.orientation == 'same' else -1), 'changed movement direction')
    require(m.problem == 'pairs' or (m.sign == 1 and a.first == k == 0), 'changed reference')
    return Comparison(a.first, a.second, k, l)


def recover() -> list[Entry]:
    verify_manifest('r408', 783)
    entries = earlier()
    for name, data in previous.build(entries).items():
        for row, saved in zip(data, rows(407, name), strict=True):
            require({k: '' if v is None else str(v) for k, v in row.items()} == saved, 'R407 '+name)
    return entries
