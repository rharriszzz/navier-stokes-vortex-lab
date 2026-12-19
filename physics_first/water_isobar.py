"""R320. Independent decimal and HEOS readings on the ambient liquid branch."""
from decimal import Decimal as D, localcontext

import CoolProp.CoolProp as CP
import numpy as np

from .cell_energy_check import gap
from .liquid_helmholtz_check import Helmholtz
from .liquid_imex import Liquid, P0, T0
from .water_translation import Isobar

WIDE = np.longdouble
PRESSURE, AMBIENT = D('101325'), D('293.15')
DELTA = D('1e-6')


def liquid_point(eos, temp, guess=D(998)):
    """Secant solve on the liquid branch, retaining the signed pressure residual."""
    prev = guess+D('.01')
    last = eos.pressure_energy(prev, temp)[0]-PRESSURE
    for _ in range(8):
        p, e = eos.pressure_energy(guess, temp)
        residual = p-PRESSURE
        if abs(residual) < D('1e-22') and guess > 0:
            return guess, e, residual
        prev, guess = guess, guess-residual*(guess-prev)/(residual-last)
        last = residual
    raise ArithmeticError('liquid isobar did not converge')


def decimal_state(eos, temp, e0):
    """Transform the (rho,T) Jacobian and independently follow constant p."""
    rho, e, residual = liquid_point(eos, temp)
    d = DELTA

    def column(dr, dt):
        right = eos.pressure_energy(rho+dr, temp+dt)
        left = eos.pressure_energy(rho-dr, temp-dt)
        return [(a-b)/(2*d) for a, b in zip(right, left)]

    pr_t, er_t = column(d, D(0))
    pt, cv = column(D(0), d)
    if min(pr_t, cv, pt) <= 0:
        raise ValueError('invalid liquid derivatives')
    pe = pt/cv
    pr = pr_t-pe*er_t
    rp, ep, plus = liquid_point(eos, temp+d, rho)
    rm, em, minus = liquid_point(eos, temp-d, rho)
    slope = (rp*(ep-e0)-rm*(em-e0))/(rp-rm)
    tangent_gap = abs((e-e0-rho*pr/pe)/slope-1)
    error = max(map(abs, (residual, plus, minus)))
    if error >= D('1e-20') or tangent_gap >= D('1e-9'):
        raise ValueError('decimal pressure or tangent')
    return (rho, e-e0, pr, pe, slope), float(error), float(tangent_gap)


def flash_state(state, temp, e0, reference):
    """Binary64 PT data, analytic pressure derivatives and an independent flash."""
    state.update(CP.PT_INPUTS, P0, temp)
    rho, e = state.rhomass(), state.umass()
    cp, alpha = state.cpmass(), state.isobaric_expansion_coefficient()
    properties = (rho, cp, state.speed_sound(), state.cvmass(),
                  state.isothermal_compressibility(), alpha)
    if (state.phase() != CP.iphase_liquid or min(properties) <= 0
            or not np.isfinite(properties).all()):
        raise ValueError('expected single-phase liquid')
    pr = state.first_partial_deriv(CP.iP, CP.iDmass, CP.iUmass)
    pe = state.first_partial_deriv(CP.iP, CP.iUmass, CP.iDmass)
    # At constant p, dh = cp dT and d(rho)/dT = -rho alpha.
    slope = e-e0+P0/rho-cp/alpha
    pt_error = gap(state.p(), P0, .003)
    state.update(CP.DmassUmass_INPUTS, float(reference[0]), float(reference[1]))
    if state.phase() != CP.iphase_liquid:
        raise ValueError('density-energy inversion left liquid branch')
    return (rho, e-e0, pr, pe, slope), pt_error, gap(state.p(), P0, .003)


def reference(n: int):
    """Compute one table for nested grids, including each extremum and ambient."""
    if n < 4 or n % 4 or np.finfo(WIDE).nmant < 63 or (P0, T0) != (101325., 293.15):
        raise ValueError('grid, precision or reference')
    water = Liquid()
    flash = CP.AbstractState('HEOS', 'Water')
    records, flash_rows, errors = [], [], []
    with localcontext() as ctx:
        ctx.prec = 48
        eos = Helmholtz()
        rho0, e0, _ = liquid_point(eos, AMBIENT)
        phases = np.arange(n//2+1)*2*np.arccos(WIDE(-1))/n
        for i, cosine in enumerate(np.cos(phases)):
            temp = AMBIENT if i == n//4 else AMBIENT+2*D(str(cosine))
            point, pressure_error, slope_error = decimal_state(eos, temp, e0)
            data, pt_error, inversion = flash_state(
                flash, float(temp), water.e, (point[0], point[1]+e0))
            records.append((i, temp, *point))
            flash_rows.append(data)
            errors.append((pressure_error, slope_error, pt_error, inversion))

    decimal_rows = [[WIDE(str(x)) for x in row[2:]] for row in records]
    exact = Isobar(*np.array(decimal_rows).T)
    binary = Isobar(*np.array(flash_rows).T)
    # Report the discrepancy between the two specific energies in absolute units.
    e_abs = exact.s+WIDE(str(e0))
    relative = {name: gap(y/x, 1., 1.e-8) for name, x, y in
                zip(('pr', 'pe', 'slope'), exact[2:], binary[2:])}
    midpoint, _ = water.thermo((exact.rho-WIDE(str(rho0))).astype(float), exact.s.astype(float))
    if not np.isfinite(midpoint).all():
        raise ValueError('nonfinite midpoint estimate')
    report = dict(count=len(errors), digits=48, rho0=str(rho0), e0=str(e0),
                  rho_gap=gap(exact.rho, binary.rho, 1.e-8),
                  e_gap=gap(e_abs, binary.s+water.e, 1.e-6), relative=relative,
                  midpoint_min=float(midpoint.min()), midpoint_max=float(midpoint.max()),
                  **dict(zip(('decimal_pressure', 'decimal_tangent', 'pt_pressure',
                              'inversion_pressure'), map(max, zip(*errors)))))
    report['samples'] = [dict(T=t, **dict(zip(Isobar._fields, map(float, row))))
                         for t, row in zip((T0+2, T0, T0-2), decimal_rows[::n//4])]
    return exact, binary, report, [(*row, dp) for row, dp in zip(records, midpoint)]


def field(table: Isobar, n: int) -> Isobar:
    """Map the unique phases to cells (i,j), with exact periodic reflection."""
    fine = 2*(len(table.rho)-1)
    if n <= 0 or fine % n:
        raise ValueError('grid must divide reference')
    j, i = np.indices((n, n))
    phase = (i+2*j) % n
    indices = np.minimum(phase, n-phase)*(fine//n)
    return Isobar(*(a[indices] for a in table))
