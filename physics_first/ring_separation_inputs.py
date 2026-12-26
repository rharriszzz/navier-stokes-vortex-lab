"""Bind the two outline movements to R387, R390 and the unchanged R395 records."""
from collections import defaultdict
from fractions import Fraction as F

from .ring_agreement_check import index
from .ring_flight_check import rows
from .ring_flight_controls import check_geometry
from .ring_outline_geometry import OFFSETS
from .ring_radius import require
from .ring_separation import Projection, ZERO


def locations():
    """Check both archived cost models assign the same coordinates in µm."""
    for observed, saved in zip(check_geometry(), rows(390, 'geometry'), strict=True):
        require({k: str(v) for k, v in observed.items()} == saved, 'flight basis')
    data = index(rows(387, 'assignments'), 'case width_mm index model')
    require(len(data) == 500, 'placement inventory')
    result = {}
    for (case, width, i, model), row in data.items():
        f, b = divmod(int(i), 5)
        require((f, b) == (int(row['facing']), int(row['far'])), 'tracing id')
        pair = tuple(Projection(int(row[p+'dx_um']), int(row[p+'dz_um']))
                     for p in ('', 'far_'))
        require(pair == (Projection(*OFFSETS[f]), Projection(*OFFSETS[b])), 'tracing positions')
        require(model in ('paired', 'separate'), 'cost model')
        key = case, width, i
        require(result.setdefault(key, pair) == pair, 'different placements')
    require(len(result) == 250, 'tracing inventory')
    return result


def movements(start, end):
    """Use only the differences between two tracings, on a common frame."""
    facing, far = (b - a for a, b in zip(start, end, strict=True))
    relative = facing - far
    require(relative == (end[0] - end[1]) - (start[0] - start[1]), 'section subtraction')
    require((relative == ZERO) == (facing == far), 'common translation')
    return facing, far, relative


def check_prediction(delta, saved):
    """In R390 the circular prediction for far minus facing is 0.060 times P."""
    require((delta.x, delta.z) == (int(saved['dx_um']), int(saved['dz_um'])), 'R390 vector')
    require((3*F(delta.x, 100), 3*F(delta.z, 100)) == (F(saved['a']), F(saved['b'])),
            'R390 coefficients')
    require(('negative', 'zero', 'positive')[delta.sign + 1] == saved['model_sign'], 'R390 sign')


def displacements(tables):
    # R399 recover() separately reconstructs every R395 source row and its group.
    xy = locations()
    flight = {p: index(rows(390, name), 'case width_mm first second')
              for p, name in [('pairs', 'comparisons'), ('original', 'assignments')]}
    groups = defaultdict(lambda: {'alert': {}, 'accurate': {}})
    centers = defaultdict(set)
    for r in rows(395, 'readings'):
        problem, serial = r['problem'], int(r['id'])
        site = r['case'], r['width_mm']
        i, j = r['first'], r['second']
        require(int(i) < int(j) if problem == 'pairs' else i == '0', 'subtraction order')
        first, second = xy[*site, i], xy[*site, j]
        u, v, p = movements(first, second)
        require(movements(second, first) == (-u, -v, -p), 'reversal')
        check_prediction(p, flight[problem].pop((*site, i, j)))
        tables['readings'].append(dict(problem=problem, id=serial, case=site[0], width_mm=site[1],
            first=i, second=j, group=r['group'], facing_dx=u.x, facing_dz=u.z, far_dx=v.x,
            far_dz=v.z, dx_um=p.x, dz_um=p.z, projection_um=p.um))
        if r['group'] in ('alert', 'accurate'):
            groups[problem, *site][r['group']][serial] = p
            x, y = F(r['facing']), F(r['far'])
            signed = min((x, y), (-x, -y)) if problem == 'pairs' else (x, y)
            centers[problem, *site, r['group']].add(signed)
    require(not any(flight.values()) and len(groups) == 20, 'missing records')
    for case in groups:
        require(centers[*case, 'alert'].isdisjoint(centers[*case, 'accurate']), 'central match')
    return groups
