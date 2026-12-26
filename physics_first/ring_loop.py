"""R386. Signed circulation and its change at fixed velocity readings.

The local traversal follows the vorticity of each section. Clockwise in
laboratory (x,z) instead gives a negative circulation on the far side.
Lengths are mm, signed integrals mm²/s, displacements integer µm.
"""
from dataclasses import dataclass
from fractions import Fraction as F

from .ring_direction import down
from .ring_direction_forward import AGREE
from .ring_gain import components, product_budget
from .ring_gain_forward import discrepancy
from .ring_mixed import FLOOR, upper
from .ring_outline import classify
from .ring_outline_difference import step
from .ring_outline_geometry import ZERO
from .ring_radius import require
from .ring_velocity_margins import Margin, outward

TARGET = F(1800)
RESOLVED = ('positive', 'negative')


def tangent(weights: dict, sign: int) -> dict:
    """Invert dn = σ(−dz,dx) without changing node addresses or taking norms."""
    require(sign in (-1, 1) and weights, 'orientation or empty weights')
    return {k: (sign*z, -sign*x) for k, (x, z) in weights.items()}


def l1(values: dict) -> F:
    return sum(abs(F(v)) for w in values.values() for v in w)


def distance(a: dict, b: dict) -> F:
    require(a.keys() == b.keys(), 'changed addresses')
    return sum(abs(F(x)-F(y)) for k in a for x, y in zip(a[k], b[k], strict=True))


def projection(weights: dict, velocities: dict, sign: int) -> tuple[F, F]:
    """Return the local contributions of u_x dx and u_z dz."""
    vector = tangent(weights, sign)
    require(l1(vector) == l1(weights), 'changed norm under permutation')
    return components(vector, velocities)


def divided_check(weights, baseline, quotient, velocities, sign, off):
    """Verify all coefficients, including zeros, before testing their sum."""
    t = step(off)[1] if off != ZERO else F(0)
    w, old, q = (tangent(v, sign) for v in (weights, baseline, quotient))
    require(w.keys() == old.keys() == q.keys() == velocities.keys(), 'divided addresses')
    require(t or (not l1(q) and w == old), 'changed identity')
    delta = {k: tuple(F(x)-F(y) for x, y in zip(w[k], old[k], strict=True)) for k in w}
    signed = {k: (t*F(x), t*F(z)) for k, (x, z) in q.items()}
    gap = upper(distance(delta, signed))
    require(gap < AGREE and l1(delta) == distance(weights, baseline)
            and l1(q) == l1(quotient), 'divided vector or l1 change')
    value, check = (sum(components(v, velocities)) for v in (delta, signed))
    return dict(step_cells=t, delta=value, divided=check, divided_norm=l1(q),
                weight_change=l1(delta), weight_error=gap,
                divided_error=discrepancy(value, check, AGREE))


def strict_sign(center: F, cost, fixed=False) -> dict:
    """A measured tie is unresolved. An identity has a different label."""
    radius = F(cost)
    require(radius >= 0 and (not fixed or center == radius == 0), 'invalid cost or identity')
    m = Margin(center, center-radius, center+radius)
    reverse = Margin(-center, -m.high, -m.low)
    state = {'pass': 'positive', 'fail': 'negative', 'unresolved': 'unresolved'}[classify(m)]
    return dict(center=center, low=m.low, high=m.high, minus=m.tests[0], plus=m.tests[1],
                reverse_minus=reverse.tests[0], reverse_plus=reverse.tests[1],
                sign='fixed' if fixed else state, strict_gap=down(abs(center)-4*radius))


@dataclass(frozen=True)
class Loop:
    value: F
    forward: float
    endpoint: float
    paired: float
    separate: float


def uncertainty(meta, off, patch, vector, divided, raw, prior, direct_cost, costs,
                base, gap, tables):
    """Charge around the loop from its own integrals and norm-preserving weights."""
    speed = max(abs(float(v)) for pair in patch.velocity.values() for v in pair)
    node = float(patch.nodes['full_charge'])
    require((speed, node, patch.radius) == tuple(float(raw[k]) for k in
            ('speed', 'node', 'velocity_error')), 'changed readings or velocity errors')
    norm, qnorm = l1(vector), divided['divided_norm']
    radius, qr = (float(raw[k]) for k in ('radius', 'divided_radius'))
    require(radius >= FLOOR and (qr >= 2*FLOOR if off != ZERO else qr == 0),
            'missing weight floor')
    product = product_budget(norm, radius, speed, patch.radius, node)
    quotient = product_budget(qnorm, qr, speed, patch.radius, node if off != ZERO else 0.)
    for p, v, terms in [('', norm, product), ('divided_', qnorm, quotient)]:
        require(v == F(raw[p+'norm']) and all(x == float(raw[p+k]) for k, x in terms.items()),
                'product cost not invariant under signed permutation')

    prior_direct, prior_forward, prior_total = (float(prior[k]) for k in
                                               ('direct_cost', 'forward_cost', 'total'))
    separate_components = outward(costs['x'], costs['z'])
    forward = max(costs['loop'], separate_components, prior_forward, direct_cost)
    endpoint = max(forward, product['product_cost'], prior_total)
    require(forward >= 2*FLOOR and direct_cost >= prior_direct, 'lost forward cost')
    divided_product = paired = separate = 0.
    if off != ZERO:
        divided_product = upper(abs(divided['step_cells'])*F(quotient['product_cost']))
        paired = outward(base.forward, forward, divided_product, 2*node,
                         divided['divided_error'], gap)
        separate = outward(base.endpoint, endpoint)
    else:
        require(direct_cost == prior_direct and float(prior['product_cost']) ==
                product['product_cost'] and gap == 0, 'changed zero loop cost')
    tables['uncertainty'].append(dict(**meta, speed=speed, velocity_error=patch.radius, node=node,
        norm=norm, radius=radius, **product, prior_direct=prior_direct, prior_forward=prior_forward,
        prior_total=prior_total, direct_cost=direct_cost, whole=costs['loop'],
        components=separate_components, forward=forward, endpoint=endpoint, divided_norm=qnorm,
        divided_radius=qr, **{'divided_'+k: v for k, v in quotient.items()},
        paired_product=divided_product, divided_error=divided['divided_error'],
        common_error=gap, paired=paired, separate=separate))
    return forward, endpoint, paired, separate


def intervals(meta, off, sign, current, base, tables):
    """Bias on the correct trace, actual reading versus target and paired change."""
    bias, final = base.value-TARGET, current.value-TARGET
    change = current.value-base.value
    require(bias+change == final, 'inconsistent target difference')
    results = {}
    for name, center, cost in [('target', final, current.endpoint),
                               ('paired', change, current.paired),
                               ('separate', change, current.separate)]:
        fixed = off == ZERO and name != 'target'
        result = results[name] = strict_sign(center, cost, fixed)
        tables['conditions'].append(dict(**meta, comparison=name, cost=cost, **result))
    require(not set(RESOLVED) <= {results[k]['sign'] for k in ('paired', 'separate')},
            'contradictory loop signs')
    require(current.value > 4*F(current.endpoint) and sign in (-1, 1), 'lost circulation')
    tables['loops'].append(dict(**meta, clockwise_sign=sign, local_target=TARGET,
        clockwise_target=sign*TARGET, clockwise=float(sign*current.value),
        local=float(current.value), original=float(base.value), original_bias=float(bias),
        target_error=float(final), target_cost=current.endpoint, target_sign=results['target']['sign'],
        change=float(change), clockwise_change=float(sign*change),
        **{name+'_'+key: r[key] for name, r in results.items() if name != 'target'
           for key in ('sign', 'strict_gap')}, paired_cost=current.paired, separate_cost=current.separate))
    return results
