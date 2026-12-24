"""R375 residuals with exact addition of the five stored nonnegative terms."""
from fractions import Fraction as F
from math import fsum

import numpy as np

from . import ring_slope_axes as axis, ring_true_width_check as initial
from .ring_contour_check import FINE
from .ring_far import ORIGINS
from .ring_gap_width import FULL
from .ring_map_check import SETTINGS
from .ring_mean_bound import COUNT
from .ring_mixed import FLOOR, ORDER, upper
from .ring_mixed_check import MID
from .ring_radius import require, within
from .ring_width_bound import moments

TERMS = ('rate_change', 'value_shift', 'value_change', 'rate_shift', 'mixed')


def corrected(data):
    """Enclose the exact sum at every index. Never shorten a previous interval."""
    radius = data['radius'].copy()
    for k in np.ndindex(radius.shape):
        contributions = [F(data[key][k]) for key in TERMS]
        require(min(contributions) >= 0, 'negative radius contribution')
        radius[k] = max(radius[k], upper(sum(contributions)))
    center = data['center']
    result = dict(data, radius=radius, lower=np.nextafter(center-radius, -np.inf),
                  upper=np.nextafter(center+radius, np.inf))
    require(np.all(result['lower'] <= data['lower']) and np.all(result['upper'] >= data['upper']),
            'narrowed residual')
    return result


def check_sums(records):
    """Check both final endpoints against the exact sum of the stored contributions."""
    count = 0
    for row in records:
        center = F(row['center'])
        radius = sum(F(row[k]) for k in TERMS)
        require(F(row['lower']) < center-radius <= center+radius < F(row['upper']),
                'residual endpoints fail to cover the exact sum')
        count += F(row['radius']) < radius
    return count


def snapshot(record):
    """Reproduce the arithmetic diagnostic on the unmodified R374 output."""
    c = F(record['center'])
    s = sum(F(record[k]) for k in TERMS)
    dl, dh = c-s-F(record['lower']), F(record['upper'])-c-s
    return dict(**record, exact_sum=s, rad_diff=F(record['radius'])-s,
                lo_slack=dl, hi_slack=dh, ok=min(dl, dh) > 0)


def settings(o, sources, origin):
    for name, setup in SETTINGS.items():
        yield name, sources[setup.source, ORDER], o.curves[origin, name], COUNT, False
    curve = o.curves[origin, 'fine']
    for n in (24, 28):
        yield f'order_{n}', sources[FINE.source, n], curve, COUNT, False
    for name in (f'samples_{COUNT//2}', 'independent'):
        yield name, sources[FINE.source, ORDER], curve, COUNT//2, name == 'independent'


def distance(first, second):
    """Keep each change before and after the arithmetic correction."""
    old, new = [initial.distance(a, b) for a, b in zip(first, second, strict=True)]
    return old, new, np.maximum(old, new)


def measure(o, sources, previous, tables):
    """Apply the R374 budget at both origins, with corrected limits at every setting."""
    groups, parts = {}, {}
    for origin in ORIGINS:
        meta = dict(**o.meta(), origin=origin, index=FULL)
        changes = {}
        for name, source, curve, count, independent in settings(o, sources, origin):
            data = moments(source, curve, count, independent)
            old = axis.remainder(data)
            new = corrected(old)
            rows = [dict(**meta, true_index=i, **{k: v[FULL, i] for k, v in new.items()})
                    for i in range(new['center'].shape[1])]
            require(check_sums(rows) == 0, 'incomplete correction')
            if name == 'fine':
                groups[origin] = (old, new)
                tables['remainder'].extend(rows)
                for row in rows:
                    i = row['true_index']
                    original = dict(row, **{k: old[k][FULL, i] for k in ('radius', 'lower', 'upper')})
                    tables['original_sums'].append(snapshot(original))
                if origin == 'peak':
                    c, r = new['center'], new['previous']
                    require(np.array_equal(np.nextafter(c-r, -np.inf), previous.lower) and
                            np.array_equal(np.nextafter(c+r, np.inf), previous.upper), 'initial limits')
            before, after, changes[name] = distance(groups[origin], (old, new))
            tables['refinements'].append(dict(**meta, setting=name, samples=count,
                order=len(data.rms), degree=data.degree, minimum=new['lower'][FULL].min(),
                maximum=new['upper'][FULL].max(), before=before[FULL], after=after[FULL],
                change=changes[name][FULL], checks=len(rows)))
        parts[origin] = {k: changes[f'{k}_{v}'] for k, v in MID.items()}
        parts[origin]['independent'] = changes['independent']
        within(list(parts[origin].values()), FLOOR, 'residual refinement')

    before, after, shift = distance(groups['peak'], groups['line'])
    within(shift, FLOOR, 'residual origin')
    errors = []
    for q, old_error in enumerate(previous.errors):
        require(old_error >= FLOOR, 'missing earlier sensitivity')
        details = [{k: v[q] for k, v in parts[g].items()} for g in ORIGINS]
        costs = [upper(fsum(r.values())) for r in details]
        total = upper(fsum([old_error, max(costs), shift[q]]))
        errors.append(total)
        if q == FULL:
            for origin, row, cost in zip(ORIGINS, details, costs, strict=True):
                tables['sensitivity'].append(dict(**o.meta(), origin=origin, index=q, **row,
                    subtotal=cost, previous=old_error, before=before[q], after=after[q],
                    shift=shift[q], total=total))
    fine = {key: pair[1] for key, pair in groups.items()}
    limits = initial.Slopes(fine['peak']['lower'], fine['peak']['upper'], errors)
    return limits, fine
