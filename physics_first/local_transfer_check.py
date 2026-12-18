"""R317. Verify saved fluxes without importing the construction.

Rebuild polynomial rates at one output, then integrate the boundary cuts
directly on exact compact and periodic fields. Positions are in h/2.
"""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
import json
from math import prod
from pathlib import Path

import numpy as np

from . import flux_work, gradient_momentum_check as reference
from . import isolated_torque, isolated_torque_check
from .disk_circulation import Edges

ROOT = Path(__file__).resolve().parents[1]/'docs/physics-first'
H, RHO = F(1, 2), F(3)
# Offset of a positive cut from the cell center indexing its volume.
CENTERS = dict(xx=(2, 0), xy=(1, 1), yy=(0, 2), kx=(1, 0), ky=(0, 1))
ROWS = (('xx', 'xy'), ('xy', 'yy'), ('kx', 'ky'))


def step(p, axis, n=1):
    return (p[0]+n, p[1]) if axis == 0 else (p[0], p[1]+n)


def shifted(key, center):
    return tuple((x+center[0], y+center[1]) for x, y in key)


def polynomial(terms):
    result = defaultdict(F)
    for key, coefficient in terms:
        result[tuple(sorted(key))] += coefficient
    return {k: c for k, c in result.items() if c}


def unpack(data):
    """Check placement, degree and independent velocities even at repeated sites."""
    if set(data) != set(CENTERS):
        raise ValueError('cut inventory')
    cuts = {}
    for name, rows in data.items():
        cuts[name] = {}
        for *samples, value in rows:
            key = tuple(map(tuple, samples))
            if (len(key) != 2+int(name.startswith('k')) or key != tuple(sorted(key))
                    or key in cuts[name] or not F(value)):
                raise ValueError('invalid product')
            if any(type(x) != int or abs(x) > 5 for point in key for x in point):
                raise ValueError('cut reach')
            if any((x+y) % 2 != 1 for x, y in shifted(key, CENTERS[name])):
                raise ValueError('off face')
            cuts[name][key] = F(value)
    return cuts


def symmetry(cuts):
    """A polar vector K and a symmetric rank-two tensor P on the square."""
    for name, terms in cuts.items():
        center = CENTERS[name]
        counts = defaultdict(F)
        for key, c in terms.items():
            # Collapse the input coordinates while retaining the component.
            axes = [y % 2 for x, y in shifted(key, center)]
            counts[sum(axes)] += c
            for sx, sy in product((-1, 1), repeat=2):
                output = prod(sx if a == 'x' else sy for a in name if a != 'k')
                sign = output*prod((sx, sy)[i] for i in axes)
                reflected = tuple(sorted((sx*x, sy*y) for x, y in key))
                if terms.get(reflected) != sign*c:
                    raise ValueError('reflected cut')
            other = name.translate(str.maketrans('xy', 'yx')).replace('yx', 'xy')
            if cuts[other].get(tuple(sorted((y, x) for x, y in key))) != c:
                raise ValueError('exchanged cut')
        if any(counts.values()):
            raise ValueError('nonzero correction in uniform flow')


def baseline(name):
    """R301 products at a cut origin. Set rho = h = 1 for coefficients."""
    j = 'xy'.index(name[1])
    if name[0] == 'k':
        # Average the two dual kinetic transfers bracketing this primal cut.
        for i, side, s in product(range(2), (-1, 1), (-1, 1)):
            p = step((0, 0), i, side)
            yield (step(p, i, s), step(p, j, -1), step(p, j)), F(1, 8)
    else:
        i = 'xy'.index(name[0])
        for s, t in product((-1, 1), repeat=2):
            yield (step((0, 0), i, s), step((0, 0), j, t)), F(1, 4)


def combined(cuts):
    return {k: polynomial([*terms.items(), *baseline(k)]) for k, terms in cuts.items()}


def target(terms, i, p, full):
    """Momentum and mass terms at face p, directly from Q and R301.

    Expand continuity from the two neighboring cell divergences. Return
    momentum pairs and mass singles for differentiation of m^2/(2r).
    """
    dm, dr = [], []
    for pair, c in terms.items():
        offsets = [r[::-1] if i else r for r in pair]
        dm.append((shifted(offsets, p), c))
    if full:
        for j, side, s in product(range(2), (-1, 1), (-1, 1)):
            a = step(step(p, i, s), j, side)
            dr.append((a, F(-side, 2)))
            for b in (p, step(p, j, 2*side)):
                dm.append(((a, b), F(-side, 4)))
    return dm, dr


def verify(cuts, terms, full=False):
    counts = {}
    for i, label in enumerate(('mx', 'my', 'kinetic')):
        p = step((0, 0), i) if i < 2 else (0, 0)
        actual = polynomial((shifted(key, step(p, j, side)), -side*c)
                            for j, name in enumerate(ROWS[i])
                            for side in (-1, 1) for key, c in cuts[name].items())
        if i < 2:
            required = target(terms, i, p, full)[0]
        else:
            required = []
            for axis, side in product(range(2), (-1, 1)):
                face = step(p, axis, side)
                dm, dr = target(terms, axis, face, full)
                required.extend(((*pair, face), c/2) for pair, c in dm)
                required.extend(((face, face, site), -c/4) for site, c in dr)
        expected = polynomial(required)
        if actual != expected:
            raise ValueError(f'{label} divergence')
        counts[label] = len(actual)
    return counts


def evaluate(cuts, field, periodic):
    """Sample by physical cut position. Zero-extend compact fields explicitly."""
    ny, nx = field.x.shape
    cache = {}

    def sample(offset):
        if offset not in cache:
            x, y = offset
            a = field[y % 2]
            dx, dy = x//2, y//2
            if periodic:
                view = np.roll(a, (-dy, -dx), axis=(0, 1))
            else:
                view = np.full_like(a, F(0))
                view[max(0, -dy):min(ny, ny-dy), max(0, -dx):min(nx, nx-dx)] = (
                    a[max(0, dy):min(ny, ny+dy), max(0, dx):min(nx, nx+dx)])
            cache[offset] = view
        return cache[offset]

    result = {}
    for name, terms in cuts.items():
        value = np.full_like(field.x, F(0))
        for key, c in terms.items():
            inputs = shifted(key, CENTERS[name])
            value += prod((sample(r) for r in inputs), start=RHO*c)
        result[name] = value
    return result


def rates(field, terms, full):
    """R315 face stencil, R301 continuity and work, independent of cut values."""
    q = reference.correction(field, terms)
    base = flux_work.rates(field, RHO, H)
    dm = Edges(*(RHO*q[i]/H + (base.momentum[i] if full else 0) for i in range(2)))
    work = [u*m for u, m in zip(field, dm)]
    density = [-u*u*dr/2 for u, dr in zip(field, base.face_density)]
    power = [a+b if full else a for a, b in zip(work, density)]
    cells = sum((a+np.roll(a, 1, axis=1-i))/2 for i, a in enumerate(power))
    return dm, cells, dict(momentum=[H**2*a.sum() for a in work],
                           density=[H**2*a.sum() if full else F(0) for a in density],
                           net=H**2*cells.sum())


def boundary(mask, flux, rate):
    """Direct signed contributions in west, east, south, north order.

    Each crossing is counted once, even when membership wraps at a seam.
    The compact cases have identically zero outer cuts.
    """
    sides = []
    for axis, a in zip((1, 0), flux):
        other = np.roll(mask, -1, axis=axis)
        sides.extend((H*a[other & ~mask].sum(), -H*a[mask & ~other].sum()))
    inside = H**2*rate[mask].sum()
    if sum(sides) != inside:
        raise ValueError('subregion boundary')
    return dict(sides=sides, rate=inside)


def field_case(cuts, field, terms, full, periodic, *, save_map=False):
    if not periodic:
        for a in field:
            isolated_torque.require_margin(a, 4)
    values = evaluate(cuts, field, periodic)
    dm, cells, power = rates(field, terms, full)
    if not periodic:
        for a in (*values.values(), *dm, cells):
            isolated_torque.require_margin(a, 1)

    # Test every singleton by depositing each cut on both sides. Then
    # use only exterior cuts for several unions, including holes and seams.
    y, x = np.indices(cells.shape)
    if periodic:
        mask = (x == 0) | ((x == x.max()) & (y == 0))
    else:
        mask = ((x == 5) & (y == 5)) | ((x == 6) & ((y == 5) | (y == 6)))
    regions = [mask, ~mask, (x+2*y) % 3 != 1, x >= 0]
    selected = {}
    for label, names, rate in zip(('mx', 'my', 'kinetic'), ROWS, (*dm, cells)):
        flux = [values[k] for k in names]
        incoming = sum(np.roll(a, 1, axis=axis)-a for a, axis in zip(flux, (1, 0)))
        if np.any(incoming != H*rate):
            raise ValueError(f'{label} singleton')
        results = [boundary(region, flux, rate) for region in regions]
        if results[-1]['rate'] or results[0]['rate'] != -results[1]['rate']:
            raise ValueError(f'{label} global balance')
        selected[label] = results[0]

    torque, cross_totals = [], []
    if not periodic:
        torque = [isolated_torque.moment(dm, H, origin)
                  for origin in ((0, 0), (F(7, 3), F(-5, 4)))]
        cross_totals = [H**2*values[k].sum() for k in (ROWS[1][0], ROWS[0][1])]
        torque.append(cross_totals[0]-cross_totals[1])
    if any(torque) or power['net'] or sum(power['momentum']+power['density']):
        raise ValueError('torque or kinetic power')
    case = dict(singletons=cells.size, unions=len(regions), force=[H**2*a.sum() for a in dm],
                torque=torque, cross_totals=cross_totals, power=power, region=selected)
    if save_map:
        case['map'] = {k: isolated_torque.sparse(H*values[k]) for k in ('kx', 'ky')}
        case['map']['cells'] = isolated_torque.sparse(H**2*cells)
    return case


def fields():
    cases = isolated_torque_check.examples()
    u, v = np.full((2, *isolated_torque_check.SHAPE), F(0))
    u[5, 5], v[5, 5] = F(1), F(2)
    cases['pair'] = Edges(u, v)
    for name, field in cases.items():
        yield name, field, False
        yield name+'_reflected', isolated_torque.reflect_x(field), False
    for ny, nx in ((3, 2), (7, 9)):
        y, x = np.indices((ny, nx))
        field = Edges((x*x+2*y+1)*F(1, 3), (3*x+y*y-x*y)*F(1, 5))
        yield f'periodic_{ny}x{nx}', field, True


def check(data, terms):
    cuts = unpack(data)
    symmetry(cuts)
    result = dict(stencils={name: dict(products=len(row), reach_half_steps=[
        max(abs(r[i]) for key in row for r in key) for i in range(2)])
        for name, row in cuts.items()})
    for name, full in [('Q', False), ('R301_plus_Q', True)]:
        table = combined(cuts) if full else cuts
        counts = verify(table, terms, full)
        cases = {}
        for key, field, periodic in fields():
            case = field_case(table, field, terms, full, periodic, save_map=key == 'pair')
            if key.endswith('_reflected'):
                original = cases[key.removesuffix('_reflected')]
                if (case['power'] != original['power']
                        or case['cross_totals'] != [-v for v in original['cross_totals']]):
                    raise ValueError('reflected work or corner flux')
            cases[key] = case
        if full and sum(cases['general']['power']['density']) != F(3, 4):
            raise ValueError('missing density power')
        if not full and cases['pair']['power']['momentum'] != [F(-3, 16), F(3, 16)]:
            raise ValueError('component exchange')
        result[name] = dict(coefficients=counts, fields=cases)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cuts', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    terms = reference.unpack(json.loads((ROOT/'r315/witness.json').read_text()))
    report = check(json.loads(args.cuts.read_text()), terms)
    with args.output.open('x') as f:
        json.dump(report, f, indent=2, default=isolated_torque_check.fraction_string)
        f.write('\n')
