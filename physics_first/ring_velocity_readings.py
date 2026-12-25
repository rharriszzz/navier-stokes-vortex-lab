"""Recover the ten 9 mm measurements before changing a single reading."""
import csv
from dataclasses import dataclass, replace
from hashlib import sha256
from io import StringIO
import json

from . import ring_gap_point_readings as point, ring_gap_readings as direct
from . import ring_gap_width_check as earlier, ring_grid_check as grid
from .ring_average import release_patches, square_rule
from .ring_contour_check import FINE
from .ring_gap_width import LABEL, selected, single
from .ring_grid import analytic, planar_velocity
from .ring_map_check import saved_interval
from .ring_mean_bound_check import probes
from .ring_mixed import H, ORDER
from .ring_radius import require
from .ring_radius_check import EVIDENCE
from .ring_reconstruct import reconstruction
from .ring_reconstruct_check import digest
from .ring_sides import SIDES
from .ring_transfer import outlines


@dataclass
class Recovered:
    cases: tuple
    rims: dict
    grids: dict
    observations: list
    budgets: dict
    scale: object


def match(study: str, tables: dict) -> list:
    """Check complete byte streams, including short rows and all charges."""
    checks = []
    for key, rows in tables.items():
        name = f'{study}/direct_{key}.csv'
        data = StringIO(newline='')
        writer = csv.DictWriter(data, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
        encoded = data.getvalue().encode()
        require(encoded == (EVIDENCE/name).read_bytes(), 'changed '+name)
        checks.append(dict(file=name, rows=len(rows), bytes=len(encoded),
                           sha256=sha256(encoded).hexdigest()))
    return checks


def original_grid(outline, sample, expected):
    """Resample only the archived fine node arrays and verify both axes and values."""
    def velocity(points):
        lab = outline.labs[FINE.source]
        return square_rule(points, sample.width, 8, lambda p: planar_velocity(lab, p))

    fixed = reconstruction(1.)
    result = fixed.sample(outline.center, outline.extent, (H, *sample.phase), velocity)
    require(digest(result) == expected['digest_512'] and
            result.u.size == 2*expected['nodes'], 'changed direct node array')
    return result


def check_limits(observations: list, repeated: list) -> None:
    """The historical all-position bound is a cross-check only."""
    all_widths = single('r376/summary', scope='all')
    summary = single('r378/summary')
    low, high = (float(summary[k]) for k in ('low_all', 'high_all'))
    require(summary['enclosure'] == all_widths['enclosure'] == 'sufficient' and
            summary['source'] == 'r376' and low == float(all_widths['low_lower']) and
            high == float(all_widths['high_upper']) and
            len(observations) == int(summary['direct_count']) == 10 and len(repeated) == 4,
            '9 mm coverage')
    for row in observations:
        p = saved_interval(row, 'pct')
        require(low <= p.low <= p.high <= high and row['decision'] == 'pass' and
                row['assumed_mm'] == row['h_mm'] == H and
                all(saved_interval(row, k) == saved_interval(summary, k)
                    for k in ('factor', 'effect')), 'prior reading')
    for row, old in zip(repeated, selected('r376/comparison'), strict=True):
        require(row['case'] == old['case'] and row['decision'] == old['decision'] and
                saved_interval(row, 'pct') == saved_interval(old, 'measured') and
                saved_interval(row, 'estimate') == saved_interval(old, 'direct'),
                'R376 point comparison')


def recover(tables: dict, controls: dict) -> Recovered:
    grid.verify_manifest('r379', 108)
    refs, cases, endpoint = earlier.inputs()
    points = [replace(c, ratio=0.) for c in cases]
    scale = saved_interval(endpoint, 'scale')
    require(scale.sign == 'negative' and scale == saved_interval(single('r375/endpoint'), 'scale'),
            'signed scale')
    checks = dict(affine=analytic(reconstruction(1.)), geometry=[], direct=[], patches=[],
                  max_relative_level=0.)
    readings = {key: [] for key in direct.TABLES}
    repeats = {key: [] for key in point.TABLES}
    rims, nets, copies = {}, {}, {}
    for o in outlines(refs, LABEL, checks):
        rims[o.side] = o
        patches = release_patches(o, FINE.source)
        checks['patches'].append(probes(o, patches))
        source = patches[FINE.source, ORDER]
        nets[o.side] = direct.measure(o, source, cases, checks, readings)
        copies[o.side] = point.measure(o, source, points, checks, repeats)
    direct.compare(refs, cases, nets, readings)
    point.compare(refs, points, copies, repeats)
    tables['recovery'] = match('r375', readings)+match('r376', repeats)
    check_limits(readings['observations'], repeats['observations'])
    for study in ('r375', 'r376'):
        prior = json.loads((EVIDENCE/study/'controls.json').read_text())
        for key in ('affine', 'geometry', 'direct', 'patches'):
            require(json.loads(json.dumps(checks[key], allow_nan=False)) == prior[key],
                    'changed '+study+' '+key)
    controls.update(checks)
    grids = {}
    for side in SIDES:
        for case in cases:
            for sample in direct.trials(case):
                expected, = (r for r in readings['nodes'] if r['case'] == case.name and
                             r['width_mm'] == sample.width and r['side'] == side)
                grids[side, case.name, sample.width] = original_grid(rims[side], sample, expected)
    budgets = {(r['side'], r['case'], r['width_mm'], r['origin']): r for r in readings['budgets']
               if r['setting'] == 'fine' and r['assumed_mm'] == H}
    require(len(budgets) == 40 and len(grids) == 20, 'direct reading inventory')
    return Recovered(cases, rims, grids, readings['observations'], budgets, scale)
