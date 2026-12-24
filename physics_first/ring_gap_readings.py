"""Direct Gaussian velocity readings on the four frozen R365 grids at 9 mm."""
from dataclasses import replace

import numpy as np

from . import ring_grid_check as grid
from .ring_contour_check import FINE
from .ring_gap_width import LABEL, full_charge, single
from .ring_grid import TAU
from .ring_map_check import saved_interval
from .ring_mean_direct import grids_for
from .ring_mixed import H
from .ring_phase import AxisCuts
from .ring_radius import require
from .ring_reconstruct import reconstruction, repeat_index
from .ring_sides import SIDES
from .ring_transfer import integrate_grid
from .ring_windows import add_allowance

TABLES = ('nodes', 'budgets', 'uncertainty', 'rims', 'charged', 'matched', 'observations')


def trials(sample):
    """Include the two endpoints once each, plus the archived width if interior."""
    return [replace(sample, ratio=r) for r in sorted({0., sample.ratio, 1.})]


def checked_archive(name, sample, values, side=None):
    keys = dict(case=sample.name)
    if side is not None:
        keys['side'] = side
    saved = single('r365/'+name, **keys)
    data = dict(**sample.meta(), **values)
    for key, v in data.items():
        raw = saved[key]
        require(v == (raw if isinstance(v, str) else float(raw)), 'R365 '+name+' '+key)


def measure(o, source, cases, controls, tables):
    """Repeat the matched controls, and apply a full correction to unchanged arrays."""
    cache = AxisCuts()
    points = o.curves['peak', 'fine'].path(np.arange(128)*TAU/128)[0]
    fixed = reconstruction(1.)
    nets = {}
    for case in cases:
        for sample in trials(case):
            meta = dict(**o.meta(), **sample.meta())
            original, report = grids_for(o, source, sample)
            budget = full_charge(report)
            archived = sample == case
            if archived:
                checked_archive('nodes', sample, report, o.side)
            grids = {n: fixed(g.axes, g.u, g.h) for n, g in original.items()}
            require(all(g.u is original[n].u and g.axes is original[n].axes and g.ratio == 1.
                        for n, g in grids.items()), 'different node readings or correction')
            reindex = repeat_index(grids[FINE.source], sample.phase, points)
            tables['nodes'].append(dict(**meta, archived=archived, **report, **budget,
                                        full_reindex=reindex))

            def trace(arrays, assumed):
                return integrate_grid(o, arrays, dict(**meta, assumed_mm=assumed),
                                      cache, controls, tables)

            def charged(raw, allowance):
                values = {k: add_allowance(v, allowance) for k, v in raw.items()}
                summary = grid.side_summary(values, o.net, o.labs[FINE.source].release)
                return values['net'], dict(allowance=allowance, **summary)

            raw = trace(grids, H)
            net, details = charged(raw, budget['full_charge'])
            tables['charged'].append(dict(**meta, assumed_mm=H, **details))
            nets[sample.name, sample.width] = net
            if archived:
                # At an interior true width R365 used a different correction.
                prior = raw if sample.width == H else trace(original, sample.width)
                old, old_details = charged(prior, report['allowance'])
                checked_archive('charged', sample, old_details, o.side)
                nets[sample.name, 'matched'] = old
    return nets


def compare(refs, cases, nets, tables):
    for case in cases:
        def observation(key):
            front, back = [nets[side][case.name, key] for side in SIDES]
            return grid.compare(front, back, refs.factor, refs.exact[LABEL])
        old = observation('matched')
        checked_archive('comparison', case, old)
        tables['matched'].append(dict(release=LABEL, **case.meta(), assumed_mm=case.width, **old))
        for sample in trials(case):
            result = observation(sample.width)
            if sample.width == case.width == H:
                prior = saved_interval(old, 'pct')
                current = saved_interval(result, 'pct')
                require(prior.value == current.value and current.low <= prior.low and
                        prior.high <= current.high, 'lost matched full-square result')
            tables['observations'].append(dict(release=LABEL, **sample.meta(), assumed_mm=H,
                                                lam=sample.ratio**2, **result))
