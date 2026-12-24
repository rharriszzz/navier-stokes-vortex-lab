"""Frozen releases and common controls for planar measurements on the two signed rims."""
from dataclasses import dataclass

import numpy as np

from . import ring_grid_check as study
from .ring_calibration import interval, rates
from .ring_contour_check import FINE
from .ring_cubic import CubicGrid
from .ring_far import ORIGINS, FarSection
from .ring_grid import GAPS, checked_trace, planar_velocity, separation, space
from .ring_map_check import AXES, FLOW, SETTINGS, saved_interval
from .ring_mixed import H, LOCAL, WIDTH
from .ring_phase import AxisCuts, reindex
from .ring_radius import require, within
from .ring_radius_check import EVIDENCE
from .ring_sensitivity import FacingSection
from .ring_sides import SIDES, TOTAL

# gap (mm), core (mm), circulation (mm²/s), tilt (degrees)
RELEASES = {
    'nominal': (8, 2, 3600, 30),
    'gamma_low': (8, 2, 3240, 30),
    'gamma_high': (8, 2, 3960, 30),
    'core_low': (8, 1.8, 3600, 30),
    'core_high': (8, 2.2, 3600, 30),
    'gap_low': (7, 2, 3600, 30),
    'gap_high': (9, 2, 3600, 30),
    'tilt_low': (8, 2, 3600, 25),
    'tilt_high': (8, 2, 3600, 35),
}
CHANGES = tuple(label for label in RELEASES if label not in GAPS)


def validate(label, case, row, front, factor):
    gap, core, gamma, tilt = RELEASES[label]
    require(case.gap == gap/1000 and case.core == core/1000 and
            case.gamma == gamma/1e6 and case.tilt == np.deg2rad(tilt), 'release identity')
    role = 'calibration' if label == 'nominal' else 'transfer'
    require(row['role'] == role and row['release'] == label and float(row['fraction']) == .5,
            'wrong control')
    effect = interval(front[label, .5, 'pair'], TOTAL)-interval(front[label, .5, 'isolated'], TOTAL)
    estimate = factor*(saved_interval(row, 'facing')-saved_interval(row, 'far'))
    residual = estimate-effect
    require(effect.sign == 'negative' and factor.sign == 'positive', 'factor or effect')
    for key, value in dict(factor=factor, estimate=estimate, effect=effect, residual=residual,
                           pct=study.PERCENT*residual/effect).items():
        require(saved_interval(row, key) == value, 'changed '+key)


@dataclass
class References:
    cases: dict
    levels: dict
    factor: object
    exact: dict
    front: dict
    back: dict


def references():
    cases, levels, factor, exact, front = study.inputs()
    require(cases.keys() == exact.keys() == RELEASES.keys() and H == .5, 'release inventory')
    for label in RELEASES:
        validate(label, cases[label], exact[label], front, factor)
    return References(cases, levels, factor, exact, front, rates(EVIDENCE/'r352', 'far.csv'))


@dataclass
class Outline:
    label: str
    side: str
    sign: int
    labs: dict
    curves: dict
    alternate: dict
    net: object
    center: np.ndarray
    extent: float
    levels: dict

    def meta(self):
        return dict(release=self.label, side=self.side)


def outlines(refs, label, controls):
    case = refs.cases[label]
    sources = (*AXES['source'], FINE.source)
    labs = {n: FacingSection(case, True, n) for n in sources}
    far = {n: FarSection(case, True, n) for n in sources}
    controls['geometry'].append(dict(release=label, facing=case.bounds(), far=far[FINE.source].bounds))
    for side, sign, sections, archive in zip(SIDES, (1, -1), (labs, far),
                                              (refs.front, refs.back), strict=True):
        ref = interval(archive[label, .5, 'pair'], FLOW)
        curves, alt, net = study.geometry(labs, sections, label, side, sign, refs.levels, ref,
                                          controls['direct'])
        require(net == saved_interval(refs.exact[label], side), 'direct measurement')
        center = curves['line', 'fine'].center
        extent = max(c.upper+max(abs(c.center-center)) for c in curves.values())
        require(extent+LOCAL < WIDTH, 'insufficient spatial coverage')
        levels = {o: refs.levels[label, side, .5, o, 'fine'] for o in ORIGINS}
        yield Outline(label, side, sign, labs, curves, alt, net, center, extent, levels)


def verify_level(outline, origin, controls):
    reference = outline.levels[origin]

    def verify(xz, area):
        w = outline.sign*outline.labs[FINE.source].vorticity(space(xz))[:, 1]
        require(xz[:, 0].max() < 0, 'midplane')
        within(area-float(reference['area_mm2']), 1e-9, 'quadrature area')
        err = within(w/float(reference['level_s'])-1., 1e-10, 'level at quadrature')
        controls['max_relative_level'] = max(controls['max_relative_level'], err)

    return verify


def integrate_grid(outline, grids, meta, cache, controls, tables):
    """Use both contour representations and all original refinements on the supplied grids."""
    groups = {}
    for origin in ORIGINS:
        rows = groups[origin] = {}
        verify = verify_level(outline, origin, controls)
        other = outline.alternate[origin]
        for name, orders in SETTINGS.items():
            grid = grids[orders.source]
            curve = outline.curves[origin, name]
            edges = cache.get(curve, grid.axes)
            fine = name == 'fine'
            alternate = cache.get(other, grid.axes) if fine else None
            if fine:
                within(max(separation(edges, curve.edges(grid.axes)),
                           separation(alternate, other.edges(grid.axes))), 1e-12, 'grid cuts')
            rows[name], variants = checked_trace(curve, grid, edges, other, alternate, not fine, verify)
            rows.update(variants)
        for name, row in rows.items():
            tables['budgets'].append(dict(**meta, origin=origin, setting=name, **row))
    values, errors = study.charges(groups)
    case = outline.labs[FINE.source].release
    tables['rims'].append(dict(**meta, **study.side_summary(values, outline.net, case)))
    tables['uncertainty'].extend(dict(**meta, **r) for r in errors)
    return values


def point_grid(outline, phase, cache: AxisCuts, controls, tables):
    spec = (H, *phase)
    meta = dict(**outline.meta(), **study.properties(spec))
    grids = {n: CubicGrid.sample(outline.center, outline.extent, spec,
                                 lambda x: planar_velocity(lab, x))
             for n, lab in outline.labs.items()}
    points = outline.curves['peak', 'fine'].path(np.arange(128)*np.pi/64)[0]
    check = reindex(grids[FINE.source], phase,
                    lambda x: planar_velocity(outline.labs[FINE.source], x), points)
    controls['reindex'].append(dict(**meta, velocity_mm_s=check))
    return integrate_grid(outline, grids, meta, cache, controls, tables)['net']
