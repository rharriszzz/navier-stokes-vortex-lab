"""R319. Exact periodic balances, R294 flux checks and two smooth refinements."""
import argparse
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from . import liquid_imex_2d as solver
from .cell_energy_check import gap, norms
from .disk_circulation import Edges
from .isolated_torque_check import fraction_string
from .pressure_work import State, balance

ROOT = Path(__file__).resolve().parents[1]/'docs/physics-first'
P0 = 101325
INPUTS = {
    '../../physics_first/liquid_imex_2d.py': '7e2edca92490cb36682fac3c36de52ab3c644bb474fff4bca394ce2732222e9d',
    '../../physics_first/flux_work.py': 'b5c6afc040079692cc6e53cca07354de93a622d72d4e1c9cc72e37049ff8c81f',
    '../../physics_first/cell_energy.py': 'e5ce2df265326adcd97fc9ffd6c09b2354fec94707f3d96345f4f01f102ae2e1',
    'r318/controls.json': '3a8d569a31bef3e767f7f4b13f061310f938c0f478c563e3655e4dd9bde89b75',
    'r318/sources.npz': 'e73ebe17aadce211038b1a18ea313569e9c15de3b5031630a39faf61ade289fd',
    'r319/PLAN.md': 'dd629686baf4465d4b13012a088cedc4b68903a40fc5aacd49210460498ccb24',
}


def inputs():
    for name, digest in INPUTS.items():
        if sha256((ROOT/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed input {name}')
    if solver.P0 != P0 or np.finfo(np.longdouble).nmant < 63:
        raise ValueError('ambient pressure or precision')


def excess(state):
    """Independent cut prediction from two jumps, without total energy."""
    rho, _, p, velocity, _ = state
    q = p/rho
    return Edges(*(-w*(np.roll(rho, -1, ax)-rho)*(np.roll(q, -1, ax)-q)/4
                   for w, ax in zip(velocity, (1, 0))))


def receipts(cuts, h):
    """Deposit each positive cut into its two cells, including the wrap."""
    result = np.zeros_like(cuts.x)
    for flux, ax in zip(cuts, (1, 0)):
        result -= flux
        dst, src = result.swapaxes(0, ax), flux.swapaxes(0, ax)
        dst[1:] += src[:-1]
        dst[0] += src[-1]
    return result/h


def coefficients():
    """Check both cells of a face with independent rho_L,R and q_L,R=p/rho.

    Rows index density and columns index q. Remove the common w/h.
    """
    eye = np.array([[F(1), F(0)], [F(0), F(1)]])
    centered = eye/2
    enthalpy = np.full_like(eye, F(1, 4))
    derivative = (np.outer(eye[0], eye[0])-np.outer(eye[1], eye[1]))/2
    jump = eye[1]-eye[0]
    for i, sign in enumerate((-1, 1)):
        compression = sign*np.outer(eye[i], eye[i])
        required = sign*(compression+derivative)
        if np.any(required != centered) or np.any(enthalpy-required != -np.outer(jump, jump)/4):
            raise ValueError('pressure work coefficients')
    return (enthalpy-centered).tolist()


def production(state, b):
    """Use the unmodified staggered solver for an independent binary64 check."""
    rho, s, p, u, v = (a.astype(float) for a in (*state[:3], *state.velocity))
    h = float(state.h)
    mean = solver.forward_mean
    mx, my = u*mean(rho, 1), v*mean(rho, 0)
    k = (solver.back_mean(mx*u, 1)+solver.back_mean(my*v, 0))/2
    U = np.stack((rho-2, mx, my, rho*s+k))
    water = SimpleNamespace(rho=2., mu=0., k=0., thermo=lambda r, e: (e/2, np.zeros_like(e)))
    slow = solver.slow(water, U, h, h)
    cx, cy = (a.astype(float) for a in b.kinetic_flux)
    # Substitute only the matched kinetic work for both energy paths.
    flux = solver.fluxes(slow._replace(work_x=cx, work_y=cy), slow.pressure, mx, my)
    dr, dmx, dmy, total = -solver.divergence(*flux, h, h)
    split = -solver.divergence(cx+mx*mean(s, 1)+u*mean(p, 1),
                               cy+my*mean(s, 0)+v*mean(p, 0), h, h)
    kinetic = np.zeros_like(rho)
    for m, dm, ax in ((mx, dmx, 1), (my, dmy, 0)):
        r = mean(rho, ax)
        # Quotient rule, then distribute each face derivative to its two cells.
        d = (2*m*dm*r-m*m*mean(dr, ax))/(2*r*r)
        kinetic += solver.back_mean(d, ax)
    mass_scale = max(1., np.max(np.abs([mx, my])))
    momentum_scale = max(1., np.max(np.abs([f[1:3] for f in flux])))
    energy_scale = max(1., np.max(np.abs([f[3] for f in flux])), np.max(np.abs(p))*max(
        np.max(abs(u)), np.max(abs(v))))
    errors = [gap(P0+slow.pressure, p, 1.e-12, np.max(abs(p))),
              gap(dr, b.density_rate.astype(float), 1.e-12, mass_scale/h)]
    for dm, ref in zip((dmx, dmy), b.momentum_rate):
        errors.append(gap(dm, ref.astype(float), 1.e-12, momentum_scale/h))
    for rate, ref in ((kinetic, b.kinetic), (total, b.original), (split, b.split)):
        errors.append(gap(rate, ref.astype(float), 1.e-12, energy_scale/h))
    for f, m, c, axis in zip(flux, (mx, my), (cx, cy), (1, 0)):
        errors.append(gap(f[3], c+m*mean(s+p/rho, axis), 1.e-12, energy_scale))
    return max(errors)


def exact_states():
    """Manufactured rational states with independent mass and speed variations."""
    y, x = np.indices((5, 7))
    rho = F(1) + ((x*x+3*y+2*x*y) % 11)*F(1, 6)
    s = ((x+2*y*y) % 9-4)*F(P0, 8)
    field = Edges(((3*x+y) % 7-2)*F(1, 3), ((x*y+2*y) % 5-1)*F(1, 4))
    flat = Edges(np.full_like(rho, F(1)), np.full_like(rho, F(-1, 4)))
    zero = np.full_like(s, F(0))

    def wrap(a):
        return np.roll(a, (1, -2), (0, 1))

    for name, r, e, velocity in (
            ('divergent', rho, s, field),
            ('shifted', wrap(rho), wrap(s), Edges(*map(wrap, field))),
            ('uniform_density', np.full_like(rho, F(2)), s, field),
            ('uniform_velocity', rho, s, flat),
            ('uniform_pressure', rho, zero, field),
            ('constant_ratio', rho, P0*(rho-2), field),
            ('constant', np.full_like(rho, F(2)), zero, flat)):
        yield name, State(r, e, P0+e/2, velocity, F(1, 2))
    one = np.full((3, 7), F(1))
    r = one.copy()
    r[:, 0] = F(2)
    yield 'column', State(r, 0*one, P0*one, Edges(one, 0*one), F(1))


def boundary(state, source):
    """Net input to the 2 × 2 block straddling both periodic seams."""
    h = state.h
    x, y = excess(state)
    cells = [0, -1]
    sides = [x[cells, -2].sum(), -x[cells, 0].sum(), y[-2, cells].sum(), -y[0, cells].sum()]
    total = h*h*source[np.ix_(cells, cells)].sum()
    if h*sum(sides) != total:
        raise ValueError('seam balance')
    return dict(west=h*sides[0], east=h*sides[1], south=h*sides[2], north=h*sides[3], net=total)


def exact_checks():
    results = {}
    for name, state in exact_states():
        b = balance(state)
        old, split = b.residuals()
        rhs = receipts(excess(state), state.h)
        if (np.any(b.dual_error) or np.any(receipts(b.kinetic_flux, state.h) != b.advective_power)
                or np.any(old != rhs) or np.any(split)):
            raise ValueError(f'local balance {name}')
        if any(a.sum() for a in (b.density_rate, *b.momentum_rate, b.advective_power,
                                 b.kinetic+b.compression, b.advection, b.original, b.split, old)):
            raise ValueError(f'global balance {name}')
        if name in ('uniform_density', 'constant_ratio', 'constant') and np.any(old):
            raise ValueError(f'null control {name}')
        if name in ('column', 'uniform_velocity', 'constant') and np.any(b.compression):
            raise ValueError(f'uniform velocity {name}')
        if name == 'divergent':
            original = old
        if name == 'shifted' and np.any(old != np.roll(original, (1, -2), (0, 1))):
            raise ValueError('shift across seam')
        area = state.h**2
        results[name] = dict(cells=old.size, min=old.min(), max=old.max(), net=area*old.sum(),
                             split_peak=abs(split).max(), kinetic=area*b.kinetic.sum(),
                             compression=area*b.compression.sum(), seam=boundary(state, old),
                             production=production(state, b))
        if name == 'column':
            results[name]['row_over_p0'] = (old[0]/P0).tolist()
    return results


def smooth(name: str, n: int) -> State:
    h = 2*np.pi/n
    x, y = np.meshgrid(np.arange(n)*h, np.arange(n)*h)
    if name == 'translation':
        rho = 2+np.cos(x+2*y)/2
        s = np.zeros_like(x)
        velocity = Edges(np.ones_like(x), np.full_like(y, -.25))
    elif name == 'compression':
        rho = 2+np.cos(2*x-y)/2+np.sin(x+y)/4
        s = P0*np.sin(x+2*y)/2
        velocity = Edges(1-np.cos(x+h/2+2*y)/2, -.25+np.sin(2*x-(y+h/2))/4)
    else:
        raise ValueError('unknown smooth case')
    return State(rho, s, P0+s/2, velocity, h)


def reference(name: str, n: int):
    """Independent wide phases, excess from density and p/rho differences."""
    h = 2*np.arccos(np.longdouble(-1))/n
    j, i = np.indices((n, n))
    a, b = h*(i+2*j), h*(2*i-j)
    if name == 'translation':
        rho = 2+np.cos(a)/2
        p = np.ones_like(a)
        u, v = p, -p/4
    else:
        rho = 2+np.cos(b)/2+np.sin(h*(i+j))/4
        p = 1+np.sin(a)/4
        u, v = 1-np.cos(a+h/2)/2, (np.sin(b-h/2)-1)/4
    state = State(rho, 2*(p-1), p, Edges(u, v), h)
    return receipts(excess(state), h)


def leading(name: str, n: int):
    """Compute h²/4 sum_j d_j[w_j d_j rho d_j(p/rho)] in units of p0."""
    rho, _, pressure, _, h = smooth(name, n)
    y, x = np.indices((n, n))*h
    a, b, c = x+2*y, 2*x-y, x+y
    q = pressure/P0/rho
    result = np.zeros_like(x)
    for axis, (da, db) in enumerate(((1, 2), (2, -1))):
        if name == 'translation':
            w, dw = (1., -.25)[axis], 0.
            dr, ddr = -da*np.sin(a)/2, -da**2*np.cos(a)/2
            dp, ddp = 0., 0.
        else:
            w = (1-np.cos(a)/2, -.25+np.sin(b)/4)[axis]
            dw = (da*np.sin(a)/2, db*np.cos(b)/4)[axis]
            dr, ddr = -db*np.sin(b)/2+np.cos(c)/4, -db**2*np.cos(b)/2-np.sin(c)/4
            dp, ddp = da*np.cos(a)/4, -da**2*np.sin(a)/4
        dq = (dp-q*dr)/rho
        ddq = (ddp-q*ddr-2*dr*dq)/rho
        result += (dw*dr+w*ddr)*dq+w*dr*ddq
    return h*h*result/4


def smooth_checks():
    results, archive = {}, {}
    for name in ('translation', 'compression'):
        rows, prior = [], {}
        for n in (64, 128, 256):
            state = smooth(name, n)
            b = balance(state)
            old, split = (a/P0 for a in b.residuals())
            predicted = reference(name, n)
            lead = leading(name, n)
            h = state.h
            dual = gap(np.array(b.dual_error), 0, 1.e-12, np.max(np.abs(b.mass))/h)
            transport = gap(receipts(b.kinetic_flux, h), b.advective_power, 1.e-12,
                            max(1., np.max(np.abs(b.kinetic_flux)))/h)
            means = {key: float(np.mean(value)/P0) for key, value in
                     (('original', b.original), ('split', b.split),
                      ('kinetic', b.kinetic), ('compression', b.compression))}
            for value in (means['original'], means['split'], means['kinetic']+means['compression'],
                          old.mean(), split.mean(), predicted.mean()):
                gap(value, 0., 1.e-12)
            measured = norms(old, prior.get('source'))
            remainder = norms(old-lead, prior.get('remainder'))
            row = dict(n=n, min=float(old.min()), max=float(old.max()), mean=float(old.mean()),
                       source=measured, leading=norms(lead), remainder=remainder,
                       split_min=float(split.min()), split_max=float(split.max()),
                       split=norms(split), means=means, production=production(state, b),
                       reference_gap=gap(old, predicted, 1.e-9), dual_gap=dual,
                       transport_gap=transport)
            gap(split, 0., 1.e-9)
            rows.append(row)
            prior = row
            for key, field in (('source', old), ('split', split), ('leading', lead)):
                archive[f'{name}_{n}_{key}'] = field
        results[name] = rows
    return results, archive


def run():
    inputs()
    result = dict(ambient=P0, excess_coefficients=coefficients(), exact=exact_checks())
    result['smooth'], archive = smooth_checks()
    return result, archive


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    folder = parser.parse_args().output
    folder.mkdir()
    report, arrays = run()
    with (folder/'controls.json').open('x') as output:
        json.dump(report, output, indent=2, default=fraction_string, allow_nan=False)
        output.write('\n')
    np.savez_compressed(folder/'sources.npz', **arrays)
