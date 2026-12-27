"""R405. First matches across ten fixed maps, for both recording allowances."""
import argparse
from collections import defaultdict
from itertools import product
from pathlib import Path

from .ring_contact_check import MEASUREMENTS
from .ring_frontier import HALF
from .ring_frontier_inputs import Entry, recover
from .ring_frontier_sweep import first, sweep
from .ring_grid_check import verify_manifest
from .ring_movements_check import errors, vector
from .ring_order_inputs import PROBLEMS
from .ring_radius import require
from .ring_registration import divide, length96
from .ring_registration_check import shifts
from .ring_separation import ZERO
from .ring_thresholds import write_csv


def records(e: Entry) -> dict:
    return dict(number=e.number, geometry=e.geometry, problem=e.model.problem,
                case=e.site[0], width_mm=e.site[1], alert=e.alert, accurate=e.accurate,
                order=e.orientation, circulation_link=e.link)


def ends(m) -> dict:
    return dict(first_a=m.a.first, second_a=m.a.second, first_b=m.b.first, second_b=m.b.second)


class Archive:
    def __init__(self):
        self.rows = defaultdict(list)
        self.saved = {}
        self.hits = defaultdict(set)

    def witness(self, e, h, g):
        """One construction per geometry and endpoint, independent of circulation."""
        key = e.geometry, h, g
        if key not in self.saved:
            index = self.saved[key] = len(self.saved)+1
            w = e.model.witness(h, g)
            f, b = e.model.read(w)
            self.rows['witnesses'].append(dict(witness=index, geometry=e.geometry,
                **length96('h', h), **length96('g', g), **errors(w.point), **shifts(w),
                **length96('facing', f), **length96('far', b)))
        return self.saved[key]

    def geometry(self, entries):
        seen = {}
        for e in entries:
            m, old = e.model, seen.get(e.geometry)
            if old is not None:
                require(m == old, 'changed geometry')
                continue
            seen[e.geometry] = m
            q = m.bounds
            g = q.at_spacing(q.spacing)
            zero = q.at_shift(ZERO)
            m.witness(q.spacing, g)
            m.witness(zero, ZERO)
            half = q.at_shift(HALF)
            self.rows['bounds'].append(dict(geometry=e.geometry, problem=m.problem,
                order=e.orientation, **ends(m), weight=m.weight, center=m.shared,
                facing_weight=m.facing.weight, far_weight=m.far.weight,
                **length96('spacing', q.spacing), **length96('two', q.two),
                **length96('four', q.four), **length96('first_g', g),
                **length96('zero_h', zero), **length96('half_h', half),
                half_witness=self.witness(e, half, HALF)))
        require(list(seen) == list(range(1, 3291)), 'geometry numbering')

    def piece(self, info, given, part, by_bound):
        idx = len(self.rows['pieces'])+1
        ties = sorted((e for b in part.winners for e in by_bound[b]), key=lambda e: e.number)
        maps = {e.site for e in ties}
        pairs = {(e.alert, e.accurate) for e in ties}
        self.rows['pieces'].append(dict(piece=idx, **info, given=given, kind=part.kind,
            **length96('lo', part.lo), **length96('hi', part.hi),
            **length96('left', part.left), **length96('right', part.right),
            slope_times_four=part.slope4, maps=len(maps), comparisons=len(pairs), orders=len(ties)))
        for entry in ties:
            scope = 'all' if info['case'] == 'all' else 'map'
            self.hits[entry.number, scope, info['measurement']].add(given)

            def at(x, y):
                h, g = (x, y) if given == 'h' else (y, x)
                return self.witness(entry, h, g)

            left = at(part.lo, part.left)
            right = at(part.hi, part.right) if part.hi is not None else left
            self.rows['ties'].append(dict(piece=idx, **records(entry), **ends(entry.model),
                                           left_witness=left, right_witness=right))

    def analyze(self, problem, site, mode, entries):
        info = dict(problem=problem, case=site[0], width_mm=site[1], measurement=mode)
        by_bound = defaultdict(list)
        for e in entries:
            if mode == 'position' or e.link is not None:
                by_bound[e.model.bounds].append(e)
        pool = set(by_bound)
        forward, inverse = (sweep(pool, given) for given in ('h', 'g'))
        start = shift = zero = half = None
        count = 0
        if pool:
            start, shift, zero = forward[0].lo, forward[0].left, forward[-1].lo
            require(forward[-1].left == inverse[0].lo == ZERO and inverse[0].left == zero and
                    inverse[-1].left == start, 'different limits')
            example = first(pool, 'g', HALF)
            half = example.left
            require(start <= half <= zero, 'half shift outside earlier bounds')
            for e in entries:
                if (mode == 'combined' and e.link is None) or e.model.bounds not in example.winners:
                    continue
                count += 1
                need = e.model.bounds.at_spacing(half)
                self.rows['half'].append(dict(scope=site[0], measurement=mode, **records(e),
                    **ends(e.model), **length96('g', HALF), **length96('h', half),
                    **length96('coordinate', divide(half, 2)), **length96('need', need),
                    witness=self.witness(e, half, HALF)))
        self.rows['summary'].append(dict(**info,
            compared=len({(e.alert, e.accurate) for e in entries}), orders=len(entries),
            eligible=sum(map(len, by_bound.values())), bounds=len(pool),
            **length96('first_h', start), **length96('first_g', shift),
            **length96('zero_h', zero), **length96('half_h', half), half_orders=count,
            h_pieces=len(forward), g_pieces=len(inverse)))
        for given, parts in [('h', forward), ('g', inverse)]:
            for part in parts:
                self.piece(info, given, part, by_bound)

    def coverage(self, entries):
        for e in entries:
            statuses = {}
            for scope, mode in product(('map', 'all'), MEASUREMENTS):
                key = e.number, scope, mode
                present = ''.join(sorted(self.hits.pop(key, set())))
                if mode == 'combined' and e.link is None:
                    require(not present, 'ineligible order won')
                    present = 'excluded'
                statuses[scope+'_'+mode] = present or 'above'
            self.rows['orders'].append(dict(**records(e), products=vector(e.products), **statuses))
        require(not self.hits, 'unassigned winning orders')


def run(folder: Path):
    verify_manifest('r405', 719)
    entries = recover()
    archive = Archive()
    archive.geometry(entries)
    for p in PROBLEMS:
        block = [e for e in entries if e.model.problem == p]
        sites = list(dict.fromkeys(e.site for e in block))
        require(len(sites) == 10, 'map inventory')
        for site in [*sites, ('all', '')]:
            group = block if site[0] == 'all' else [e for e in block if e.site == site]
            for mode in MEASUREMENTS:
                archive.analyze(p, site, mode, group)
    archive.coverage(entries)
    expected = dict(bounds=3290, witnesses=3349, half=174, summary=44,
                    pieces=366, ties=1718, orders=31230)
    require({name:len(data) for name,data in archive.rows.items()} == expected,
            'incomplete first-match inventory')
    folder.mkdir()
    for name, data in archive.rows.items():
        write_csv(folder/(name+'.csv'), data)
        print(name, len(data))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
