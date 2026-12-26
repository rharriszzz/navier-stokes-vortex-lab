"""Recover the R400 changes and the full-range circulation constructions."""
from collections import defaultdict
from fractions import Fraction as F

from .ring_allowance import largest
from .ring_allowance_check import recover
from .ring_coexist import inside
from .ring_contact import Record
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_radius import require
from .ring_separation_check import comparisons, levels, products
from .ring_separation_inputs import displacements
from .ring_sides import SIDES


def check_families(saved, links, section, terms, side):
    """Also substitute R399's assignments, which can use nonzero residuals."""
    choices = {}
    for r in saved:
        group = frozenset(map(int, r['equations'].split()))
        require(group not in choices and 0 <= F(r['factor']) <= 4, 'invalid R399 family')
        choices[group] = r
    full = set(largest(choices))
    require(full == {g for g, values in section.complete}, 'different full families')
    for group in full:
        values = tuple(map(F, choices[group]['values'].split()))
        require(inside(values, *terms), 'R399 full allowance')
        for i, link in links.items():
            a, b = link.read(side, values)
            require((a == b) == (section.codes[i] in group), 'R399 substitution')


def inputs():
    verify_manifest('r401', 634)
    cases = recover()  # Rebuild R395, R397 and the nine R398 tables, including exclusions.
    families = defaultdict(list)
    for r in rows(399, 'families'):
        families[r['problem'], r['case'], r['width_mm'], r['side']].append(r)
    tables = defaultdict(list)
    groups = displacements(tables)
    ends = {(r['problem'], r['id']): (int(r['first']), int(r['second']))
            for r in tables['readings']}
    result = []
    for meta, links, terms, sections, _ in cases:
        site = meta['problem'], meta['case'], meta['width_mm']
        readings = groups.pop(site)
        require(levels(meta, readings, tables) == (0, 0), 'unexpected exact tie')
        require(set(comparisons(meta, readings, links, tables)) == set(links), 'link inventory')
        for side in SIDES:
            check_families(families.pop((*site, side)), links, sections[side], terms[side], side)
        banks = [(i, j, set(active)) for i, j, active in products(links, sections)]
        covered = {k for i, j, active in banks for k in active}
        require(banks and covered == set(links), 'missing assignment')
        records = {group: {i: Record(*ends[site[0], i], p) for i, p in values.items()}
                   for group, values in readings.items()}
        result.append((meta, records, links, banks))
    require(not groups and not families and len(result) == 20, 'missing map')
    for name in ('readings', 'levels', 'links', 'gaps'):
        for observed, saved in zip(tables[name], rows(400, name), strict=True):
            fields = {k: '' if v is None else str(v) for k, v in observed.items()}
            require(fields == saved, 'R400 '+name)
    return result
