"""Two prescribed periods on the original patches, with the original smooth tapers."""
from fractions import Fraction as F
from itertools import product

import numpy as np
from scipy.special import roots_legendre

from .ring_fine_rules import A, SLOPES
from .ring_radius import require, within
from .ring_radius_check import read
from .ring_square_flux import Coefficient, down, thresholds, up, wave_certificate
from .ring_square_interval import Box, INV_K, K, PI, UNIT, sincos

PRECISION = 10**21


def tapers(peaks, axes):
    prior = wave_certificate(peaks, axes)
    require(read('r439/taper.csv') == [{k: str(v) for k, v in prior.items()}], 'original taper')
    first = F(4, 13)
    second = max(first/5, first**2)
    inv = INV_K.ends()[1]/2
    speed = up(Box.point(2).sqrt().ends()[1]*inv)
    height = up(2*inv**2)
    slope = up(1+2*first*speed+second*height)
    return {'wide': prior, 'narrow': dict(prior, speed=speed, height=height, slope=slope)}


def quarter_means(rim, grid, tables):
    """Analytic per-unit-amplitude means. Opposite half periods cancel exactly."""
    peak = tuple(Box.point(float(x)) for x in rim.curves['peak', 'fine'].center)
    sign = 1 if rim.side == 'facing' else -1
    factor = INV_K*Box.span(F(2*UNIT, PI.hi), F(2*UNIT, PI.lo))
    a, w = roots_legendre(24)
    norms = []
    for p in product(*grid.axes):
        parent = tuple(F(float(c)) for c in p)
        x, z = (sincos(K*(Box.point(c)-o))[1]*factor for c, o in zip(parent, peak, strict=True))
        norm = (x.square()+z.square()).sqrt()
        norms.append(norm.ends())
        sums = np.zeros((2, 2))
        for i, j in product((-1, 1), repeat=2):
            row = dict(side=rim.side, x=parent[0], z=parent[1], dx=F(i, 8), dz=F(j, 8))
            points = np.array(p)[:, None]+np.array([[i], [j]])/8+a/8
            coords = points-rim.curves['peak', 'fine'].center[:, None]
            for name, v in (('x', x.times(i*sign)), ('z', z.times(j*sign)), ('norm', norm)):
                lo, hi = v.ends()
                row[name+'_low'], row[name+'_high'] = down(lo, PRECISION), up(hi, PRECISION)
            for idx, (wave, k) in enumerate([('wide', 4*np.pi), ('narrow', 8*np.pi)]):
                mu = sign*(np.sin(k*coords) @ w)/(2*k)
                for l, name in enumerate('xz'):
                    expected = float(row[name+'_low']) if not idx else 0.
                    within(mu[l]-expected, 1e-14, wave+' child mean')
                    row[wave+'_'+name] = float(mu[l])
                sums[idx] += mu
            tables['means'].append(row)
        within(sums, 1e-14, 'quarter sums')
    require(len(norms) == 110 and max(lo for lo, _ in norms) <= min(hi for _, hi in norms),
            'different norms within patch')
    return down(max(x for x, _ in norms), PRECISION), up(max(y for _, y in norms), PRECISION)


def signed_coefficient(a, b, taper):
    """Use signed integrals before orienting A to make J positive."""
    total, error, low, high = (x+y for x, y in zip(a, b, strict=True))
    require(low > 0 or high < 0, 'wave sign unresolved')
    direction = 1 if low > 0 else -1
    limits = (low, high) if direction > 0 else (-high, -low)
    return direction, Coefficient(abs(total), error, *limits).multiple(1/taper)


def examples(rims, grids, sides, scale, limits, tables):
    peaks = [rim.curves['peak', 'fine'].center for rim in rims]
    patches = [grid.axes for grid in grids]
    bounds = tapers(peaks, patches)
    norms = [quarter_means(r, g, tables) for r, g in zip(rims, grids, strict=True)]
    require(len(tables['means']) == 880, 'quarter count')
    for name, taper in bounds.items():
        limit = taper['slope']
        a, b = (side[name] for side in sides)
        direction, coeff = signed_coefficient(a, b, limit)
        magnitude = norms if name == 'wide' else [(F(0), F(0))]*2
        low, high = (max(pair) for pair in zip(*magnitude, strict=True))
        tables['waves'].append(dict(wave=name, period_mm=F(1, 2 if name == 'wide' else 4),
            positive_J_amplitude_sign=direction, **taper, facing_low=magnitude[0][0],
            facing_high=magnitude[0][1], far_low=magnitude[1][0], far_high=magnitude[1][1],
            max_low=low, max_high=high))
        rates = list(thresholds('wave', coeff, scale, limits))
        for row in rates:
            contact = row['contact']
            tables['contacts'].append(dict(**dict(row, kind=name),
                eta_low=low*contact/limit, eta_high=high*contact/limit))
        if name == 'wide':
            old = [r for r in read('r439/decisions.csv') if r['kind'] == 'wave']
            for r, prior in zip(rates, old, strict=True):
                require(r['side'] == prior['side'] and r['slope_s'] == prior['slope_s']
                        and r['sensitivity'] >= F(prior['sensitivity']), 'prior wave comparison')
                within(float(r['contact']-F(prior['contact'])), 1e-10, 'prior wave contact')
        for slope in SLOPES:
            for sign in (-1, 0, 1):
                amplitude = sign*slope/limit
                front, back = amplitude*a[0], -amplitude*b[0]
                flow = front-back
                side = 'lower' if flow > 0 else 'upper' if flow < 0 else 'none'
                change = -F(scale.value)*abs(flow)
                guard = rates[0]['strict_rate']*slope*abs(sign)
                remaining = {f'{key}_{test}': value-(guard if key == side else 0)
                             for key, margin in limits.items()
                             for test, value in zip(('minus', 'plus'), margin.tests, strict=True)}
                require(flow == direction*sign*slope*coeff.center
                        and 0 <= guard <= change, 'wave sign or guard')
                if sign:
                    require(coeff.high <= A*sum(r['coarse'][2] for r in sides), 'coarse bound')
                    if not high:
                        require(coeff.high <= A*sum(r['fine'][2] for r in sides), 'fine bound')
                tables['examples'].append(dict(wave=name, slope=slope, sign_A=sign,
                    amplitude=amplitude, facing=front, far=back, J=flow, side=side,
                    eta_low=low*abs(amplitude), eta_high=high*abs(amplitude),
                    scaled=F(scale.value)*flow, guarded_magnitude=guard,
                    **remaining, spends=min(remaining.values()) <= 0))
        print(name, 'amplitude sign for positive J', direction, 'full η at .009',
              float(high*SLOPES[1]/limit), 'contact slope', rates[0]['slope_s'])
