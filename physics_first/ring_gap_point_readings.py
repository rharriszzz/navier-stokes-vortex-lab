"""Bind the prior endpoints and repeat only the four point readings on the frozen grids."""
from dataclasses import replace
from fractions import Fraction as F

import numpy as np

from . import ring_gap_width_check as prior, ring_grid_check as grid
from .ring_calibration import Interval
from .ring_contour_check import FINE
from .ring_gap_remainder import TERMS
from .ring_gap_width import FULL, LABEL, Transfer, full_charge, selected, single, validation
from .ring_grid import TAU
from .ring_map_check import saved_interval
from .ring_mean_direct import grids_for
from .ring_mean_range_check import minimum
from .ring_mixed import FLOOR, H, upper
from .ring_offsets import DIRECTIONS
from .ring_offsets_check import add, fixed, maximum
from .ring_phase import AxisCuts
from .ring_radius import require
from .ring_reconstruct import reconstruction, repeat_index
from .ring_sides import SIDES
from .ring_transfer import integrate_grid
from .ring_windows import add_allowance

TABLES = ('nodes', 'budgets', 'uncertainty', 'rims', 'charged', 'observations')


def same_rows(records, archive, name):
    # csv.DictWriter writes empty cells for None and for columns absent
    # from a short quadrature row. Compare every column as it appears on disk.
    for i, (actual, old) in enumerate(zip(records, archive, strict=True)):
        require(actual.keys() <= old.keys(), 'extra field in R375 '+name)
        for key, expected in old.items():
            value = actual.get(key)
            reported = '' if value is None else str(value)
            require(reported == expected, f'changed R375 {name} row {i} field {key}')


def derivative(scale):
    """Reconstruct the archived λ derivative bounds without new nonpoint readings."""
    data = selected('r375/remainder', index=FULL)
    require(len(data) == 128, 'rate controls')
    for row in data:
        center = F(float(row['center']))
        radius = sum(F(float(row[k])) for k in TERMS)
        require(F(float(row['radius'])) >= radius and
                F(float(row['lower'])) < center-radius <= center+radius < F(float(row['upper'])),
                'rate remainder')
    errors = {s: float(single('r375/sensitivity', side=s, origin='peak')['total']) for s in SIDES}
    require(min(errors.values()) >= FLOOR, 'rate floors')
    coefficients = {(r['side'], int(r['true_index'])): r for r in data if r['origin'] == 'peak'}
    signed = []
    for i in range(32):
        def limit(side, key):
            return Interval.around(float(coefficients[side, i][key]), errors[side])
        a = limit('facing', 'lower')-limit('far', 'upper')
        b = limit('facing', 'upper')-limit('far', 'lower')
        signed.append(dict(release=LABEL, index=FULL, true_index=i, **grid.columns(
            minimum=a, maximum=b, lower=scale*b, upper=scale*a)))
    same_rows(signed, selected('r375/signed'), 'signed rates')
    lower = minimum([saved_interval(r, 'lower') for r in signed])
    higher = maximum(*(saved_interval(r, 'upper') for r in signed))
    residual = single('r375/residual_limits', index=FULL)
    require((lower, higher) == tuple(saved_interval(residual, k) for k in ('lower', 'upper')),
            'derivative residual limits')
    directions = []
    for axis in DIRECTIONS:
        keys = dict(index=FULL, axis=axis)
        sectors = selected('r375/sectors', **keys)
        costs = selected('r375/charges', origin='peak', **keys)
        errors = selected('r375/uncertainty', origin='peak', **keys)
        require(len(sectors) == 64 and all(tuple(r['side'] for r in group) == SIDES
                for group in (costs, errors)) and all(float(r['floor']) == FLOOR for r in errors),
                'derivative sectors or charges')
        error, charge = [upper(sum(float(r['total']) for r in group)) for group in (errors, costs)]
        low = Interval.around(min(float(r['minimum']) for r in sectors), error)
        high = Interval.around(max(float(r['maximum']) for r in sectors), error)
        fields = dict(minimum=low, maximum=high, low_pct=scale*high, high_pct=scale*low,
                      allowance=abs(scale)*fixed(charge))
        saved = single('r375/ranges', **keys)
        require(all(v == saved_interval(saved, k) for k, v in fields.items()), 'derivative axis')
        directions.append(fields)
    x, z = directions
    extra = add(x['allowance'], z['allowance'])
    d = add(lower, x['low_pct'], z['low_pct'])-extra
    e = add(higher, x['high_pct'], z['high_pct'], extra)
    row = single('r375/slopes', index=FULL)
    require((d, e) == tuple(saved_interval(row, k) for k in ('lower', 'upper')) and
            d.sign == e.sign == 'positive', 'width derivative')
    return row


def inputs():
    grid.verify_manifest('r376', 115)
    refs, cases, start = prior.inputs()
    same_rows([start], selected('r375/endpoint'), 'full square')
    scale = saved_interval(start, 'scale')
    rate = derivative(scale)
    values = selected('r375/values')
    probes = selected('r375/initial_probes')+values
    errors = [dict(side=r['side'], index=int(r['index']),
                   **{k: float(r[k]) for k in ('net_alternate', 'net_gauss', 'net_drift')})
              for r in probes]
    charges, extra = validation(scale, [dict(side=r['side'], difference=float(r['difference']))
                                        for r in values], errors)
    same_rows(charges, selected('r375/validation'), 'value validation')
    rule = Transfer.from_rows(start, rate, extra)
    earlier = selected('r375/direct_observations')
    require(len(earlier) == 10, 'R375 direct count')
    same_rows(rule.conditions(), selected('r375/conditions'), 'strict tests')
    same_rows([rule.summary(earlier)], selected('r375/summary'), 'previous decision')
    same_rows(prior.compare_values(rule, [dict(r, lam=float(r['lam'])) for r in earlier]),
              selected('r375/comparison'), 'observed intervals')
    return refs, [replace(c, ratio=0.) for c in cases], rule, extra


def measure(o, source, cases, controls, tables):
    """Use direct point velocities at all source orders, then change only the inverse."""
    cache, nets = AxisCuts(), {}
    points = o.curves['peak', 'fine'].path(np.arange(128)*TAU/128)[0]
    inverse = reconstruction(1.)
    for sample in cases:
        require(sample.width == 0., 'nonpoint reading')
        meta = dict(**o.meta(), **sample.meta())
        nodes, report = grids_for(o, source, sample)
        charge = full_charge(report)
        grids = {n: inverse(g.axes, g.u, g.h) for n, g in nodes.items()}
        require(all(g.u is nodes[n].u and g.axes is nodes[n].axes and g.ratio == 1.
                    for n, g in grids.items()), 'changed grid or correction')
        reindex = repeat_index(grids[FINE.source], sample.phase, points)
        tables['nodes'].append(dict(**meta, archived=False, **report, **charge, full_reindex=reindex))
        raw = integrate_grid(o, grids, dict(**meta, assumed_mm=H), cache, controls, tables)
        values = {k: add_allowance(v, charge['full_charge']) for k, v in raw.items()}
        summary = grid.side_summary(values, o.net, o.labs[FINE.source].release)
        tables['charged'].append(dict(**meta, assumed_mm=H, allowance=charge['full_charge'], **summary))
        nets[sample.name] = values['net']
    return nets


def compare(refs, cases, nets, tables):
    for sample in cases:
        f, b = (nets[s][sample.name] for s in SIDES)
        result = grid.compare(f, b, refs.factor, refs.exact[LABEL])
        tables['observations'].append(dict(release=LABEL, **sample.meta(), assumed_mm=H,
                                           lam=0., **result))
    for key in TABLES:
        old = selected('r375/direct_'+key, width_mm=0.)
        same_rows(tables[key], old, 'point '+key)
    for r, previous in zip(tables['observations'], selected('r375/comparison', lam=0.), strict=True):
        require(previous['case'] == r['case'] and previous['decision'] == r['decision'] and
                saved_interval(previous, 'measured') == saved_interval(r, 'pct'),
                'prior point interval')
