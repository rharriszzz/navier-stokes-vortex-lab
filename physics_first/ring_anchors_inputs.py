"""Recover R411 and bind each record to its earlier classification and endpoints."""
from . import ring_vertical_check as previous
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_radius import require
from .ring_vertical_inputs import comparison, groups, recover as earlier


def recover():
    verify_manifest('r412', 865)
    inputs = earlier()
    entries, signs, _ = inputs
    tables = previous.build(*inputs)
    for name, data in tables.items():
        for row, saved in zip(data, rows(411, name), strict=True):
            require({k: '' if v is None else str(v) for k, v in row.items()} == saved, 'R411 '+name)
    retained = {(r['problem'], int(r['id'])): r for r in rows(395, 'readings')
                if r['group'] in ('alert', 'accurate')}
    seen = set()
    for e in entries:
        p, m = e.model.problem, e.model
        for group, idx, pair in [('alert', e.alert, m.a), ('accurate', e.accurate, m.b)]:
            key = p, idx
            if key in seen:
                continue
            r = retained[key]
            seen.add(key)
            require((r['case'], r['width_mm']) == e.site and r['group'] == group and
                    (int(r['first']), int(r['second'])) == (pair.first, pair.second), 'record identity')
    require(len(seen) == 1407 and seen == set(retained), 'missing records')
    return entries, signs, retained, tables
