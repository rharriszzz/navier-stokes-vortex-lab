"""Recover all seven R406 comparison tables and check R387 component inputs."""
from collections import defaultdict

from . import ring_rounding_check as previous
from .ring_contact_check import MEASUREMENTS
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_order_inputs import PROBLEMS
from .ring_radius import require
from .ring_rounding_inputs import Entry, recover as earlier


def groups(entries: list[Entry]):
    """Each reference on ten maps, followed by its pooled list of within-map orders."""
    for problem in PROBLEMS:
        block = [e for e in entries if e.model.problem == problem]
        sites = list(dict.fromkeys(e.site for e in block))
        require(len(sites) == 10, 'map inventory')
        for site in [*sites, ('all', '')]:
            group = block if site[0] == 'all' else [e for e in block if e.site == site]
            for mode in MEASUREMENTS:
                yield problem, site, mode, group


def recover() -> list[Entry]:
    verify_manifest('r407', 763)
    entries = earlier()
    tables = defaultdict(list)
    full = previous.rulers(tables)
    costs = previous.geometry(entries, full, tables)
    previous.half_step(entries, full, costs, tables)
    for args in groups(entries):
        previous.summarize(*args, costs, tables)
    sizes = dict(bands=30, phases=138, geometry=3290, wide=9, half=58, summary=44, ties=405)
    require({k: len(v) for k, v in tables.items()} == sizes, 'R406 inventory')
    for name, data in tables.items():
        for row, saved in zip(data, rows(406, name), strict=True):
            require({k: '' if v is None else str(v) for k, v in row.items()} == saved, 'R406 '+name)

    offsets = ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1))
    todo = {(site, i, reference) for site in {entry.site for entry in entries} for i in range(25)
            for reference in ('paired', 'separate')}
    for r in rows(387, 'assignments'):
        i = int(r['index'])
        todo.remove(((r['case'], r['width_mm']), i, r['model']))
        f, b = divmod(i, 5)
        actual = tuple(int(r[k]) for k in ('dx_um', 'dz_um', 'far_dx_um', 'far_dz_um'))
        require(actual == offsets[f]+offsets[b], 'R387 signed components')
    require(not todo, 'lost displacement record')
    return entries
