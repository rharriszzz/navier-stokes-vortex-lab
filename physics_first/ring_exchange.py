"""One-sided rates of sectional area gained and lost at coincident release rims."""
from dataclasses import dataclass

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq

from .ring_contour import contour, edge_differences, periodic_derivative
from .ring_radius import A, DRIFT, GAMMA, NORMAL, NU, require, within
from .ring_strain import dot

TAU = 2*np.pi
SPEED = 1e-5  # mm/s
FLOOR = 1e-4  # mm²/s
ROOT = 2e-5   # rad
ZEROS = ((128, 1e-3), (512, 1e-6), (2048, 1e-12))


@dataclass
class Split:
    entry: float
    exit: float
    roots: np.ndarray
    slopes: np.ndarray
    bound: float = 0.


def split_arcs(roots, evaluate, primitive, derivative):
    """Integrate unclipped profiles over arcs with fixed sign, including the seam."""
    roots = np.sort(np.asarray(roots) % TAU)
    require(len(roots) % 2 == 0, 'odd crossing count')
    slopes = derivative(roots)
    if len(roots):
        require(np.min(np.diff(np.r_[roots, roots[0]+TAU])) > .01, 'unresolved spacing')
        require(np.min(abs(slopes)) > .001 and np.all(slopes*np.roll(slopes, 1) < 0),
                'unresolved simple zero')
    bounds = np.unique(np.r_[0., roots, TAU])
    pieces = np.diff(primitive(bounds))
    middle = evaluate((bounds[:-1]+bounds[1:])/2)
    # A root within the requested tolerance of the seam can cut a tiny end piece.
    require(np.all(pieces*middle >= -1e-12), 'inconsistent sign on arc')
    return Split(np.maximum(pieces, 0.).sum(), np.maximum(-pieces, 0.).sum(), roots, slopes)


class FourierRim:
    """Real trigonometric interpolation of the signed area density in mm²/s/rad."""

    def __init__(self, samples):
        n = len(samples)
        require(n >= 8 and n % 2 == 0 and np.isfinite(samples).all(), 'invalid rim')
        self.k = np.arange(n//2+1)
        self.c = np.fft.rfft(samples)/n
        self.c[1:-1] *= 2
        self.d1 = np.sum(abs(self.c)*self.k)
        self.d2 = np.sum(abs(self.c)*self.k**2)

    def evaluate(self, angles, order=0):
        phase = np.exp(1j*np.asarray(angles)[..., None]*self.k)
        if order == -1:
            return (phase[..., 1:] @ (self.c[1:]/(1j*self.k[1:]))).real + self.c[0].real*angles
        return (phase @ (self.c*(1j*self.k)**order)).real

    def split(self, count=2048, tolerance=1e-12):
        """Each bracket must exclude zero or have a derivative of one sign."""
        require(count >= 2*self.k[-1] and 0 < tolerance < TAU/count, 'zero settings')
        step = TAU/count
        # Midpoint tests use global derivative bounds of this interpolant only.
        coefficient = self.c/2
        coefficient[0] *= 2
        values = np.fft.irfft(coefficient, n=2*count, norm='forward')
        slopes = np.fft.irfft(1j*self.k*coefficient, n=2*count, norm='forward')
        clear = abs(values[1::2]) > self.d1*step/2 + 1e-10
        monotone = abs(slopes[1::2]) > self.d2*step/2 + 1e-10
        require(np.all(clear | monotone), 'possible tangency or missed roots')
        ends = values[::2]
        hits = np.flatnonzero((ends >= 0) != (np.roll(ends, -1) >= 0))
        roots = []
        for j in hits:
            lo, hi = j*step, (j+1)*step
            if abs(ends[j]) < 1e-12:
                roots.append(lo)
            elif abs(ends[(j+1) % count]) < 1e-12:
                roots.append(hi)
            else:
                roots.append(brentq(self.evaluate, lo, hi, xtol=tolerance))
        result = split_arcs(roots, self.evaluate, lambda t: self.evaluate(t, -1),
                            lambda t: self.evaluate(t, 1))
        result.bound = .5*self.d1*len(roots)*tolerance**2
        return result


def cubic_split(samples):
    """Use an independent piecewise polynomial and exact segment integrals."""
    grid = np.linspace(0, TAU, len(samples)+1)
    curve = CubicSpline(grid, np.r_[samples, samples[0]], bc_type='periodic')
    roots = curve.roots(extrapolate=False)
    require(np.isfinite(roots).all(), 'degenerate cubic')
    roots = roots[roots < TAU]
    return split_arcs(roots, curve, curve.antiderivative(), curve.derivative())


def root_shift(reference, other):
    """Match cyclically without treating equivalent seam locations as far apart."""
    require(len(reference.roots) == len(other.roots), 'crossing count changed')
    if not len(reference.roots):
        return 0.
    def shifted(i):
        return (np.roll(other.roots, i)-reference.roots+np.pi) % TAU - np.pi
    i = min(range(len(reference.roots)), key=lambda j: max(abs(shifted(j))))
    require(np.all(reference.slopes*np.roll(other.slopes, i) > 0), 'crossing reversed')
    return max(abs(shifted(i)))


def rim_rates(section, center, fraction, scale, orders, saved, fine=False):
    """Use the matched R339 level and lab-loop derivative. SI until conversion."""
    level, radius, ray, interior, weights, margin = contour(section, center, fraction, scale, orders)
    within(level-saved['level_s'], 1e-9, 'level reconstruction')
    step = TAU/len(ray)
    rim = center + radius[:, None]*ray
    tangent = periodic_derivative(rim)
    outward = np.cross(tangent, NORMAL)
    length = np.linalg.norm(tangent, axis=1)
    within(1e6*.5*step*(radius @ radius)-saved['area_mm2'], 1e-9, 'area reconstruction')
    require(margin > 0 and np.all(dot(outward, ray) > 0), 'orientation or identity')
    u, jac, omega, lap, grad = section.state(rim)
    within(u[:, 1], 1e-12, 'normal velocity')
    within(omega[:, [0, 2]], 1e-10, 'tilted vorticity')
    within((omega[:, 1]-level)/scale, 1e-10, 'rim residual')
    descent = -dot(grad, ray)
    require(descent.min()*A/scale > .02, 'lost descent')
    coarea = radius/descent
    require(level**2*step*coarea.sum()/GAMMA > .1, 'lost flux slope')
    g = np.linalg.norm(grad, axis=1)
    stretch = dot(jac[:, 1], omega)
    diffusion = NU*lap[:, 1]
    excess = stretch + diffusion - saved['level_rate_s2']
    relative = 1000*excess/g
    density = 1e6*excess*coarea
    water = -1000*dot(u, grad)/g
    material = 1000*step*(water @ (g*coarea))

    # Independent Eulerian level-set speed less local water velocity. Use the
    # Cartesian tangent for the normal and arc element rather than coarea.
    _, _, fd_grad, lab = edge_differences(section, rim, u, orders.divisor)
    fd_descent = -dot(fd_grad, ray)
    require(fd_descent.min()*A/scale > .02, 'independent descent')
    def projected(lab_rate, velocity):
        radial = (lab_rate-saved['loop_level_rate_s2'])/fd_descent
        return 1e6*dot(radial[:, None]*ray-velocity, outward)

    independent = projected(lab, u)
    check_speed = independent/(1000*length)
    alternate = cubic_split(independent)
    profile = FourierRim(density)
    main = profile.split()
    values = dict(entry=main.entry, exit=main.exit, water=material,
                  alt_entry=alternate.entry, alt_exit=alternate.exit,
                  alt_water=1e6*step*dot(u, outward).sum(), count=len(main.roots),
                  speed_error=abs(check_speed-relative).max(),
                  root_error=root_shift(main, alternate),
                  coarea=1e6*step*coarea.sum(), level_s=level,
                  level_rate_s2=saved['level_rate_s2'])
    if not fine:
        return values
    within(values['speed_error'], SPEED, 'local speed')
    within(values['root_error'], ROOT, 'independent roots')
    within(length-g*coarea, 1e-11, 'arc element')
    within(weights @ section.vorticity(interior)[:, 1]/GAMMA-fraction, 1e-9, 'flux')
    within(step*dot(u, tangent).sum()/GAMMA-fraction, 1e-9, 'velocity loop')
    strain = section.state(interior)[1][:, 1, 1]
    values['strain_water'] = -1e6*(weights @ strain)
    values['flow_water'] = -1e6*(saved['stretch']+saved['advection'])/level
    values['viscous'] = -1e6*saved['diffusion']/level
    values['fixed'] = saved['area_rate_mm2_s']
    values['net_residual'] = main.entry-main.exit-values['viscous']
    values['fixed_residual'] = main.entry-main.exit+material-values['fixed']
    values['alt_residual'] = alternate.entry-alternate.exit+values['alt_water']-values['fixed']
    for name in ('net_residual', 'fixed_residual', 'alt_residual'):
        within(values[name], FLOOR, name)
    for key in ('entry', 'exit', 'water'):
        within(values[key]-values['alt_'+key], FLOOR, 'independent '+key)
    for key in ('strain_water', 'flow_water'):
        within(values[key]-material, FLOOR, key)

    # Shift lab rate and velocity together, including the large normal motion.
    drifted = projected(lab-fd_grad @ DRIFT, u+DRIFT)
    shifted = cubic_split(drifted)
    values['drift_speed'] = within((drifted-independent)/(1000*length), 1e-6, 'drift speed')
    values['drift_water'] = within(1e6*step*(outward @ DRIFT).sum(), 1e-6, 'drift water')
    for key in ('entry', 'exit'):
        values['drift_'+key] = within(getattr(shifted, key)-getattr(alternate, key),
                                      1e-6, 'drift '+key)

    sensitivity = []
    for count, tol in ZEROS:
        split = profile.split(count, tol)
        shift = root_shift(main, split)
        sensitivity.append(dict(brackets=count, tolerance=tol, entry=split.entry,
                                exit=split.exit, shift_rad=shift, bound=split.bound))
    last = sensitivity[-2]
    within(last['shift_rad'], ROOT, 'last zero refinement')
    # Bound the strips between matched zeros using |q| <= sup |q'| distance.
    values['zero_bound'] = .5*profile.d1*len(main.roots)*(values['root_error']+1e-12)**2
    values['zero_bound'] += last['bound']+main.bound
    for key in ('entry', 'exit'):
        values['zero_'+key] = within(abs(last[key]-values[key])+values['zero_bound'],
                                     FLOOR, 'last zero '+key)
    profiles = dict(angle_rad=np.arange(len(ray))*step, x_mm=rim[:, 0]*1000,
                    z_mm=rim[:, 2]*1000, arc_mm_rad=1000*length,
                    stretch_s2=stretch, diffusion_s2=diffusion, gradient_s_m=g,
                    water_mm_s=water, relative_mm_s=relative, alt_mm_s=check_speed,
                    density_mm2_s_rad=density, alt_density_mm2_s_rad=independent)
    return values, profiles, main, alternate, sensitivity
