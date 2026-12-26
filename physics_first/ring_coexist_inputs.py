"""Bind each equality to both R395 readings and recover the complete R397 comparison."""
from collections import defaultdict
from dataclasses import dataclass

from .ring_ambiguity import ORIENTATIONS, allowed
from .ring_ambiguity_check import key, source
from .ring_coexist import primitive
from .ring_consistent import dot, subtract
from .ring_consistent_check import banks, collisions, expressions, summarize
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_order_inputs import PROBLEMS
from .ring_radius import require
from .ring_sides import SIDES


@dataclass(frozen=True)
class Link:
    alert: int
    accurate: int
    orientation: str
    first: tuple
    second: tuple
    equations: tuple

    @property
    def name(self):
        return f'{self.alert}/{self.accurate}'

    def read(self, side, x):
        i = SIDES.index(side)
        u = dot(self.first[i], x)
        v = dot(self.second[i], x)
        return u, v if self.orientation == 'same' else -v


def verify_prior(tables):
    for name in ('terms', 'orientations', 'links', 'summary', 'certificates'):
        for a, b in zip(tables[name], rows(397, name), strict=True):
            require({k: str(v) if v is not None else '' for k, v in a.items()} == b, 'R397 '+name)


def inputs():
    verify_manifest('r398', 574)
    sites, readings = source()
    saved = defaultdict(list)
    terms = banks(sites, saved)
    cases = {}
    for problem, count in zip(PROBLEMS, (377, 49), strict=True):
        records = readings[problem]
        labels = expressions(records)
        prior = collisions(problem, records, terms, saved)
        for site in [*sites, None]:
            summarize(problem, site, records, prior, saved)
        masks = {ORIENTATIONS[v]: v for v in allowed(problem)}
        groups = {site: [] for site in sites}
        for (i, j), r in prior.items():
            if not r['signed']:
                continue
            options = [x for x in r['consistent'].split() if x in masks]
            require(options == [r['signed_choice']], 'nonunique orientation')
            name = options[0]
            a, b = labels[i], labels[j]
            eqs = tuple(primitive(subtract(u, v, s)) for u, v, s in zip(a, b, masks[name], strict=True))
            require(key(r) == key(records[i]) == key(records[j]), 'mixed maps')
            groups[key(r)].append(Link(i, j, name, a, b, eqs))
        require(sum(map(len, groups.values())) == count, 'signed count')
        for site in sites:
            cases[problem, site] = (groups[site], {side: terms[*site, side] for side in SIDES})
    verify_prior(saved)
    return cases
