"""Far-side measurements for the nine R349 releases, in SI unless labeled."""
import argparse
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path

import numpy as np

from .ring_contour import periodic_derivative
from .ring_contour_check import FINE, VARIATIONS
from .ring_radius import DRIFT, FRACTIONS, NORMAL, NU, require, within
from .ring_radius_check import EVIDENCE, read, save_json
from .ring_sections import frame
from .ring_sensitivity import FacingSection, Release, contour
from .ring_sensitivity_check import (LIMITS, gaussian, inputs as preparations, reference,
                                     scaling, summarize, variants, verify_budget)
from .ring_sides import TOTAL
from .ring_strain import RADIUS, dot
from .ring_thresholds import write_csv

ORIGINS = ('peak', 'line')
MODES = ('isolated', 'pair')


def inputs():
    manifest = (EVIDENCE/'r352/inputs.sha256').read_text().splitlines()
    require(len(manifest) == 26, 'incomplete R352 manifest')
    for line in manifest:
        digest, path = line.split()
        require(sha256(Path(path).read_bytes()).hexdigest() == digest, path)
    require(FRACTIONS == (.25, .5, .75), 'circulation fractions')
    return {name: case for name, (case, _) in preparations().items()}


def bounds(case: Release):
    """R351 separation and descent using this row's width, gap and tilt."""
    a, g = case.core, case.gap
    c, s = np.cos(case.tilt), np.sin(case.tilt)
    d = np.hypot(g+2*RADIUS*c, 2*RADIUS*s)/a
    rho = RADIUS/a-1.44
    right = (g*c+RADIUS*(3*c*c-s*s))/a-1.44
    clearance = g/2+2*RADIUS*c-1.44*a
    require(rho >= 5.37 and right > RADIUS/a+1.44 and clearance > 0, 'far separation')
    k = 1/rho

    def ratio(b):
        return np.exp(-d*d+2*d*b)

    def descent(low, high):
        b = high+.04
        return np.exp(-b*b-k*b)*(2*(low-.04)-k-ratio(b)*(2*(d+b)+k))

    inner = np.exp(-.34**2-.34*k)
    outer = np.exp(-1.36**2+1.44*k)*(1+ratio(1.44))
    first, last = descent(.30, 1.), descent(1., 1.40)
    require(inner > .81 and outer < .21 and min(first, last) > .02, 'far component')
    return dict(distance_a=d, left_min_a=rho, right_min_a=right,
                min_midplane_mm=1000*clearance, partner_ratio_max=ratio(1.44),
                inner_min=inner, outer_max=outer, descent_inner=first, descent_outer=last)


class FarSection(FacingSection):
    """Rotate about the drift axis so that the far tangent becomes +y."""

    rotation = np.array([[3., 0., -4.], [0., -5., 0.], [-4., 0., -3.]])/5

    def __init__(self, case, paired, count=512):
        super().__init__(case, paired, count)
        self.bounds = bounds(case)
        q = self.rotation
        within(q.T @ q-np.eye(3), 1e-14, 'orthogonality')
        within(np.linalg.det(q)-1, 1e-14, 'rotation')
        within(q @ DRIFT-DRIFT, 1e-14, 'drift')
        point, tangent, basis = frame(180, case.gap, case.tilt)
        within(tangent+NORMAL, 1e-14, 'far tangent')
        within(np.cross(*basis)-tangent, 1e-14, 'lab orientation')
        # The cut lies exactly in y = 0, even though sin(pi) rounds away from zero.
        point[1] = 0.
        basis[:, 1] = 0.
        self.origin = point @ q.T
        self.basis = basis @ q.T
        within(np.cross(*self.basis)-NORMAL, 1e-14, 'loop orientation')
        self.sources = [(x @ q.T, dl @ q.T) for x, dl in self.sources]
        self.axes = [(p @ q.T, axis @ q.T) for p, axis in self.axes]


def laboratory(section, lab, origin, scale, row):
    """Check circulation and stretching without rotating the laboratory field."""
    center = section.peak if origin == 'peak' else section.origin
    q = section.rotation
    level, radii, rays, points, weights, _, _ = contour(
        section, center, row['fraction'], scale, FINE)
    rim = (center + radii[:, None]*rays) @ q
    require(rim[:, 0].max() < 0, 'lab separation')
    dl = 2*np.pi/len(rim)*periodic_derivative(rim)
    area = -.5e6*np.cross(rim-center @ q, dl)[:, 1].sum()
    flux = dot(lab.velocity(rim), dl).sum()
    residual = within(-lab.vorticity(rim)[:, 1]/level-1, 1e-10, 'lab signed level')
    within(area-row['area_mm2'], 1e-9, 'lab oriented area')
    within(flux/lab.release.gamma-row['fraction'], 1e-9, 'lab circulation')
    strain = -1e6*(weights @ lab.state(points @ q)[1][:, 1, 1])
    within(strain-row['flow_mm2_s'], LIMITS[TOTAL], 'lab normal strain')
    return dict(lab_x_max_mm=1000*rim[:, 0].max(), lab_area_mm2=area, lab_flux=flux,
                lab_strain_mm2_s=strain, lab_rim_relative=residual)


def references():
    """R349 isolated facing cuts and R351 far cuts, for both origins."""
    previous = {}
    for source in ('r349', 'r351'):
        for row in read(source+'/budgets.csv'):
            if row['resolution'] != 'fine':
                continue
            if source == 'r349':
                if row['case'] != 'isolated':
                    continue
                label, mode = row['release'], row['case']
            else:
                if row['side'] != 'far':
                    continue
                label = {8.: 'nominal', 9.: 'gap_high'}[float(row['gap_mm'])]
                mode = MODES[int(row['paired'])]
            key = source, label, mode, float(row['fraction']), row['origin']
            previous[key] = {k: float(row[k]) for k in (*LIMITS, 'area_mm2', 'level_s')}
    require(len(previous) == 78, 'reference inventory')
    return previous


def run(folder: Path):
    cases = inputs()
    previous = references()
    folder.mkdir()
    checks = dict(radius_m=RADIUS, nu=NU, gaussian=[], geometry=[], laboratory=[],
                  references=[], scaling=[])
    seen = set()
    for case in cases.values():
        if (case.core, case.gamma) not in seen:
            checks['gaussian'].extend(gaussian(case))
            seen.add((case.core, case.gamma))
    save_json(folder/'controls.json', checks)
    budgets, errors, rates = [], [], []
    nominal = {}
    for label, case in cases.items():
        for mode in MODES:
            paired = mode == 'pair'
            lab = FacingSection(case, paired)
            sections = {n: FarSection(case, paired, n) for n in (*VARIATIONS['source'], FINE.source)}
            section = sections[FINE.source]
            if not paired:
                scale = section.vorticity(section.origin[None])[0, 1]
            meta = dict(release=label, case=mode)
            offsets = {str(n): (s.basis @ (s.peak-s.origin)/case.core).tolist()
                       for n, s in sections.items()}
            checks['geometry'].append(dict(
                **meta, **asdict(case), bounds=section.bounds, scale_s=scale,
                line_mm=(1000*section.origin @ section.rotation).tolist(),
                normal=(-NORMAL).tolist(), peak_offsets_a=offsets))
            save_json(folder/'controls.json', checks)
            for f in FRACTIONS:
                groups = {}
                for origin in ORIGINS:
                    rows = groups[origin] = {}
                    tag = dict(**meta, origin=origin, fraction=f)
                    for name, row in variants(sections, origin, f, scale):
                        require(np.isfinite(list(row.values())).all(), 'nonfinite budget')
                        row['frame_x_max_mm'] = row.pop('x_max_mm')
                        rows[name] = row
                        budgets.append(dict(**meta, origin=origin, resolution=name, **row))
                        if name != 'fine':
                            continue
                        write_csv(folder/'budgets.csv', budgets)
                        verify_budget(row, case.gamma)
                        check = laboratory(section, lab, origin, scale, row)
                        checks['laboratory'].append(dict(**tag, **check))
                        key = mode, f, origin
                        if label == 'nominal':
                            nominal[key] = row
                        if label.startswith('gamma'):
                            k = case.gamma/cases['nominal'].gamma
                            checks['scaling'].append(dict(**tag, factor=k, **scaling(row, nominal[key], k)))
                        for source in ('r349', 'r351'):
                            if source == 'r349' and paired:
                                continue
                            if source == 'r351' and label not in ('nominal', 'gap_high'):
                                continue
                            baseline = previous[source, label, *key]
                            checks['references'].append(dict(**tag, source=source, **reference(row, baseline)))
                    require(len(rows) == 11, 'refinement inventory')
                summary, breakdown = summarize(groups)
                rates.append(dict(**meta, fraction=f, **summary))
                for origin, charges in breakdown.items():
                    for term, values in charges.items():
                        errors.append(dict(**meta, fraction=f, origin=origin, term=term, **values))
                write_csv(folder/'budgets.csv', budgets)
                write_csv(folder/'uncertainty.csv', errors)
                write_csv(folder/'far.csv', rates)
                save_json(folder/'controls.json', checks)
                print(label, mode, f, summary[TOTAL], flush=True)
    require(len(budgets) == 1188 and len(checks['references']) == 78
            and len(checks['scaling']) == 24 and len(checks['laboratory']) == 108,
            'incomplete measurement')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
