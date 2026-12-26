"""R389. Compare direct divided weights with both signed endpoint projections."""
from dataclasses import dataclass
from fractions import Fraction as F


from .ring_direction_forward import AGREE
from .ring_far import ORIGINS
from .ring_grid import partitions
from .ring_loop import distance as exact_distance, l1
from .ring_mixed import FLOOR, upper
from .ring_opposite_inputs import layout
from .ring_outline_geometry import OFFSETS, labels
from .ring_outline_measure import PRIMARY
from .ring_outline_weights import TRIALS, order, route, weight_cost
from .ring_radius import require, within
from .ring_secant import MOVED, divided, steps
from .ring_shear_inputs import saved
from .ring_velocity_margins import distance, outward
from .ring_velocity_weights import contrast, gather, integrated, node_keys, projected


@dataclass(frozen=True)
class Secant:
    value: dict
    change: dict
    radius: float
    step: F


def endpoints(lattice, side, sample, grid):
    """Keep the projections on native cuts, including coarse quadrature."""
    result = {}
    for i, off in enumerate(OFFSETS[1:], start=1):
        form = lattice.forms[off]
        row = saved('r383/weight_costs', case=sample.name, side=side, **labels(off),
                    form='absolute', origin='peak')
        form.radius = float(row['total'])
        require(form.radius >= FLOOR, 'lost endpoint weight floor')
        for origin in ORIGINS:
            for name in TRIALS:
                path = form.paths[origin, route(name)]
                if name == 'independent':
                    w = projected(path.rim, grid, path.edges)
                else:
                    phase = sample.phase if name == 'relabeled' else None
                    w = integrated(path.rim, grid, path.edges, order(name), phase)
                result[i, origin, name] = w
    return result


def build(lattice, endpoints, sample, side, grid, i, j, tables):
    require((i, j) in MOVED, 'invalid displaced pair')
    meta = dict(case=sample.name, side=side, first=i, second=j)
    start, end = OFFSETS[i], OFFSETS[j]
    first, second = lattice.forms[start], lattice.forms[end]
    h, length = steps(start, end)
    t = float(length)
    values = {}
    errors = []
    for origin in ORIGINS:
        for name in TRIALS:
            path = origin, route(name)
            a, b = first.paths[path], second.paths[path]
            phase = sample.phase if name == 'relabeled' else None
            q = divided(a, b, grid, order(name), phase)
            reverse = divided(b, a, grid, order(name), phase)
            cuts = partitions(a.edges, b.edges)
            wa, wb = (integrated(v.rim, grid, cuts, order(name), phase) for v in (a, b))
            native = endpoints[j, origin, name]-endpoints[i, origin, name]
            same = distance(q, (wb-wa)/t)
            separate = distance(q, native/t)
            reverse_error = distance(q, -reverse)
            residual = distance(t*q, native)
            within([same, reverse_error, residual], AGREE, 'direct secant identity')
            errors.append((same, separate, reverse_error))
            values[origin, name] = native/t if name == 'independent' else q
            tables['identities'].append(dict(**meta, origin=origin, setting=name, shared=same,
                separate=separate, reverse=reverse_error, residual=residual))

    refined = weight_cost(meta, values, grid, 0., tables)
    floor = outward(first.radius, second.radius)
    shared, native, reversal = map(max, zip(*errors, strict=True))
    # Keep all three discrepancies even where two are nearly the same.
    radius = outward(max(refined, floor), shared, native, reversal)
    require(radius >= 2*FLOOR, 'lost secant floor')

    keys = node_keys(grid, sample.phase)
    primary = gather(keys, values[PRIMARY])
    change = contrast(lattice.weights[end][PRIMARY], lattice.weights[start][PRIMARY])
    signed = {k: tuple(length*F(v) for v in w) for k, w in primary.items()}
    gap = upper(exact_distance(change, signed))
    within(gap, AGREE, 'direct peak coefficients')
    tables['radii'].append(dict(**meta, dx_cells=h[0], dz_cells=h[1], step=length,
        first_radius=first.radius, second_radius=second.radius, floor_sum=floor,
        refined=refined, shared=shared, native=native, reversal=reversal, radius=radius,
        norm=l1(primary), delta_norm=l1(change), coefficient_error=gap))
    for k, v in primary.items():
        tables['weights'].append(dict(**meta, i=k[0], j=k[1], qx=v[0], qz=v[1]))
    return Secant(primary, change, radius, length)


def resolve(outline, sample, grid, tables):
    lattice = layout(outline, sample, grid)
    arrays = endpoints(lattice, outline.side, sample, grid)
    return {(i, j): build(lattice, arrays, sample, outline.side, grid, i, j, tables)
            for i, j in MOVED}
