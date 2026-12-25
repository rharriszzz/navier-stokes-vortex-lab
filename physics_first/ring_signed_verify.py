"""Check signed derivatives and their integrals against the repeated independent splits."""
from fractions import Fraction as F

from . import ring_grid_check as grid
from .ring_calibration import Interval
from .ring_far import ORIGINS
from .ring_gap_point import total
from .ring_gap_width import FULL
from .ring_gap_width_check import centered_checks
from .ring_mean_modes import basis
from .ring_mixed import FLOOR
from .ring_offsets import DIRECTIONS
from .ring_radius import require, within
from .ring_sides import SIDES
from .ring_true_width import RATE
from .ring_true_width_check import LEVELS


def reconstruct(o, source, groups, responses, error, sites, previous, tables):
    """Check both origins at each direct site, first locally, then using the common series."""
    direct = {(r['origin'], r['trial'], r['axis']): r['expected'] for r in tables['probes']
              if r['side'] == o.side}
    full = {(r['origin'], r['site'], float(r['lam'])): r for r in previous['probes']
            if r['side'] == o.side}
    integrals = {(r['origin'], r['site']): r for r in previous['integrals'] if r['side'] == o.side}
    for origin in ORIGINS:
        group = groups[origin]
        low, high = [group[k][FULL] for k in ('lower', 'upper')]
        for site, phase in sites.items():
            meta = dict(**o.meta(), origin=origin, site=site, index=FULL)
            x, z = [direct[origin, site, axis] for axis in DIRECTIONS]
            terms = [response.at(t) for response, t in zip(responses, phase, strict=True)]
            for lam in LEVELS:
                original = full[origin, site, lam]
                require(tuple(float(original['phase_'+d]) for d in DIRECTIONS) == phase
                        and int(original['index']) == FULL, 'split site')
                weights = basis(lam, RATE)
                lo, hi = low @ weights, high @ weights
                value = float(original['rate'])
                residual = value-(x+z)
                require(lo <= residual <= hi, 'split residual outside its own limits')
                a, b = (total(Interval.around(v, error), *terms) for v in (lo, hi))
                require(a.low <= value <= b.high, 'reconstructed derivative')
                tables['reconstruction'].append(dict(**meta, lam=lam, rate=value, x=x, z=z,
                    residual=residual, lower=lo, upper=hi, predicted_low=a.low, predicted_high=b.high))

            # Each degree-31 Bernstein basis function integrates to 1/32.
            # The two signed reference integrals are constant in λ.
            row = integrals[origin, site]
            changes = [float(row[k]) for k in ('change', 'integral')]
            require(float(row['point']) == float(full[origin, site, 0.]['net']) and
                    float(row['square']) == float(full[origin, site, 1.]['net']) and
                    changes[0] == float(row['square'])-float(row['point']), 'value endpoints')
            difference = within(changes[0]-changes[1], 1e-9, 'derivative integral')
            require(difference == float(row['discrepancy']), 'integrated check')
            left, right = [F(x)+F(z)+sum(map(F, row_values))/(RATE+1) for row_values in (low, high)]
            require(all(left <= F(v) <= right for v in changes), 'integrated residual outside limits')
            tables['integrals'].append(dict(**meta, x=x, z=z, change=changes[0], integral=changes[1],
                discrepancy=difference, lower=left, upper=right))

    centered_checks(o, source, groups, sites, tables)
    # At λ=0 only the centered mixed variation remains. Keep the raw
    # R374 radius as a separate test, before any extra arithmetic guard.
    for row in tables['centered']:
        if row['side'] == o.side:
            old, = [r for r in tables['remainder'] if r['origin'] == row['origin']
                    and r['side'] == o.side and r['true_index'] == 0]
            raw = old['original_radius']
            within([row[k] for k in ('centered', 'independent', 'reconstructed')], raw,
                   'original point interaction')
            row['original_radius'] = raw
            row['index'] = FULL


def contrasts(label, sites, scale, errors, bounds, tables):
    """Check signed facing minus far for every split and every integrated change."""
    lo, hi = bounds
    for name, kind in (('reconstruction', 'rate'), ('integrals', 'integral')):
        rows = {(r['origin'], r['site'], r.get('lam'), r['side']): r[kind] for r in tables[name]}
        for origin in ORIGINS:
            for site in sites:
                for lam in (LEVELS if kind == 'rate' else (None,)):
                    f, b = [Interval.around(rows[origin, site, lam, s], errors[s]) for s in SIDES]
                    signed = scale*(f-b)
                    require(lo.low <= signed.low <= signed.high <= hi.high, 'signed '+kind)
                    tables['checks'].append(dict(release=label, origin=origin, site=site,
                        index=FULL, kind=kind, lam=lam, **grid.columns(facing=f, far=b,
                            probe=signed, lower=lo, upper=hi)))
