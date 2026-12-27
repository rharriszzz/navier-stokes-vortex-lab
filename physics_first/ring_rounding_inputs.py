"""Recover the seven R405 tables and their R395–R404 controls before rounding."""
from . import ring_frontier_check as previous
from .ring_contact_check import MEASUREMENTS
from .ring_flight_check import rows
from .ring_frontier_inputs import Entry, recover as earlier
from .ring_grid_check import verify_manifest
from .ring_movements import POSITIONS
from .ring_order_inputs import PROBLEMS
from .ring_radius import require
from .ring_rounding import Length, Q


def recover() -> list[Entry]:
    verify_manifest('r406', 742)
    require(tuple(Length(p.x, p.z, 2) for p in POSITIONS) == Q*2, 'changed flight positions')
    entries = earlier()
    archive = previous.Archive()
    archive.geometry(entries)
    for problem in PROBLEMS:
        records = [e for e in entries if e.model.problem == problem]
        sites = list(dict.fromkeys(e.site for e in records))
        require(len(sites) == 10, 'map inventory')
        for site in [*sites, ('all', '')]:
            group = records if site[0] == 'all' else [e for e in records if e.site == site]
            for mode in MEASUREMENTS:
                archive.analyze(problem, site, mode, group)
    archive.coverage(entries)
    expected = dict(bounds=3290, witnesses=3349, half=174, summary=44,
                    pieces=366, ties=1718, orders=31230)
    require({k: len(v) for k, v in archive.rows.items()} == expected, 'R405 inventory')
    for name, data in archive.rows.items():
        for row, saved in zip(data, rows(405, name), strict=True):
            require({k: '' if v is None else str(v) for k, v in row.items()} == saved, 'R405 '+name)
    return entries
