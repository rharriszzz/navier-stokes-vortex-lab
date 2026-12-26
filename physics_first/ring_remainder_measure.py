"""R393. Keep the slope, both curvature costs and the separate endpoint discrepancy."""
from dataclasses import dataclass
from fractions import Fraction as F

import numpy as np

from .ring_direction_forward import AGREE, METHODS
from .ring_far import ORIGINS
from .ring_flight import Observation
from .ring_gain import AXES, components, product_budget
from .ring_gain_forward import discrepancy, relabel
from .ring_grid import SHIFT
from .ring_map_check import SETTINGS
from .ring_mixed import upper
from .ring_outline_measure import PRIMARY
from .ring_outline_weights import TRIALS, charge, norm
from .ring_parity import ZERO, combine, direction
from .ring_radius import require, within
from .ring_remainder import PARTS, forward
from .ring_velocity_margins import outward
from .ring_velocity_weights import gather, node_keys


def scalar(x, e):
    return Observation(F(x), F(e), F(e), F(e))


@dataclass(frozen=True)
class Shift:
    smooth: Observation
    jump: Observation
    remainder: Observation

    def minus(self, other):
        return Shift(self.smooth.minus(other.smooth), self.jump.minus(other.jump),
                     self.remainder.minus(other.remainder))

    def average(self, other):
        def mean(a, b):
            return combine((F(1, 2), a), (F(1, 2), b))
        return Shift(mean(self.smooth, other.smooth), mean(self.jump, other.jump),
                     mean(self.remainder, other.remainder))


FIXED = Shift(ZERO, ZERO, ZERO)


def integrate(meta, sample, patch, form, tables):
    rows = {}
    for origin in ORIGINS:
        for name in TRIALS:
            k = origin, name
            u = patch.grids[SETTINGS[name].source] if name in SETTINGS else patch.fine
            if name == 'relabeled':
                u = relabel(u, sample.phase)
            require(node_keys(u, sample.phase) == form.keys, 'changed sampling')
            path = form.paths[k]
            v = forward(path, u.u)
            if name in METHODS:
                drift = abs(v-forward(path, u.u+SHIFT))
                within(drift, AGREE, 'remainder drift')
            velocity = gather(form.keys, u.u)
            for j, part in enumerate(PARTS):
                products = components(gather(form.keys, form.values[k][j]), velocity)
                for c, axis in enumerate(AXES):
                    error = discrepancy(products[c], v[j, c], AGREE)
                    row = dict(**meta, origin=origin, setting=name, part=part, component=axis,
                        product=products[c], direct=v[j, c], error=error,
                        drift=drift[j, c] if name in METHODS else None)
                    tables['forward'].append(row)
                    rows[origin, name, j, c] = row
    return rows


def forward_charge(group, rows, j, c, node, tables):
    errors, budgets = [], {}
    for o in ORIGINS:
        primary = F(rows[o, 'fine', j, c]['direct'])
        change = {n: upper(abs(primary-F(rows[o, n, j, c]['direct']))) for n in TRIALS}
        within(change['relabeled'], AGREE, 'relabeled integral')
        drift = upper(max(rows[o, n, j, c]['drift'] for n in METHODS))
        budgets[o] = charge(change, drift)
        errors.extend(rows[o, n, j, c]['error'] for n in TRIALS)
    shift = discrepancy(*(rows[o, 'fine', j, c]['direct'] for o in ORIGINS))
    total = outward(max(b['subtotal'] for b in budgets.values()), shift, node)
    for o in ORIGINS:
        tables['changes'].append(dict(**group, component=AXES[c], origin=o, **budgets[o],
                                     shift=shift, node=node, cost=total, error=max(errors)))
    return total, max(errors)


def measure(meta, sample, patch, form, reference, tables):
    rows = integrate(meta, sample, patch, form, tables)
    node = float(patch.nodes['full_charge'])
    speed = float(np.max(abs(patch.fine.u)))
    parts = []
    for j, part in enumerate(PARTS):
        group = dict(**meta, part=part)
        cost = [forward_charge(group, rows, j, c, node, tables) for c in range(2)]
        direct, error = [outward(*pair) for pair in zip(*cost, strict=True)]
        radius = form.radii[j]
        size = norm(form.values[PRIMARY][j])
        budget = product_budget(size, radius, speed, patch.radius, node)
        total = outward(max(direct, budget['product_cost']), error)
        x, z = (rows[*PRIMARY, j, c]['product'] for c in range(2))
        item = scalar((x+z)*form.scale, F(total)*form.scale)
        tables['uncertainty'].append(dict(**group, norm=size, radius=radius, speed=speed,
            velocity_error=patch.radius, node=node, **budget, forward_cost=direct, error=error,
            total=total, x=x, z=z, value=item.value, cost=item.direct, sign=direction(item)))
        parts.append(item)

    # The native comparison tests the sum, so apply its discrepancy to
    # that sum. Keep the full weight discrepancy and the scalar residual.
    slope = F(reference['predicted'])
    observation = F(reference['observed'])
    remainder = observation-slope
    analytic = sum(v.value for v in parts)
    mismatch = discrepancy(analytic, remainder, AGREE)
    identity = upper(F(form.agreement)*(F(speed)+F(patch.radius)))
    extra = form.scale*F(identity)+F(mismatch)
    cost = sum(v.direct for v in parts)+extra
    result = Shift(*parts, scalar(remainder, cost))
    tables['moves'].append(dict(**meta, scale=form.scale, slope=slope, observed=observation,
        analytic=analytic, remainder=remainder, mismatch=mismatch, agreement=form.agreement,
        identity=identity, extra=extra, cost=cost, sign=direction(result.remainder)))
    require(F(reference['residual']) == remainder, 'changed finite reference')
    return result
