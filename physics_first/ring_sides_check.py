"""Run the R351 comparison from the repository root, preserving partial evidence."""
import argparse
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path

import numpy as np

from .ring_contour_check import FINE, VARIATIONS
from .ring_radius import A, FRACTIONS, GAMMA, GAPS, NU, require, within
from .ring_radius_check import EVIDENCE, save_json
from .ring_sensitivity import FacingSection
from .ring_sensitivity_check import (LIMITS, archive, gaussian, reference, summarize,
                                     variants, verify_budget)
from .ring_sides import (COMPONENTS, SIDES, TOTAL, OrientedSection, Rate, comparison,
                         laboratory_check, release)
from .ring_strain import RADIUS
from .ring_thresholds import write_csv

ORIGINS = ('peak', 'line')


def inputs():
    lines = (EVIDENCE/'r351/inputs.sha256').read_text().splitlines()
    require(len(lines) == 19, 'input count')
    for line in lines:
        expected, name = line.split()
        require(sha256(Path(name).read_bytes()).hexdigest() == expected, name)
    require((RADIUS, A, GAMMA, NU, GAPS, FRACTIONS) ==
            (.015, .002, .0036, 1.0034e-6, (.008, .009), (.25, .5, .75)), 'release inputs')


def compare_sides(gap, f, summaries, fine):
    for quantity in COMPONENTS:
        def value(side, paired):
            row = summaries[gap, side, paired, f]
            return Rate(row[quantity], row['error_'+quantity])

        result = comparison(value('facing', True), value('far', True),
                            value('facing', False), value('far', False))
        for origin in ORIGINS:
            # Directly from the two moving loops, without the paired facing rate.
            one = fine[gap, 'facing', False, f, origin]['loop_'+quantity]
            back = fine[gap, 'far', True, f, origin]['loop_'+quantity]
            within(one-back-result['bias'], 2*LIMITS[quantity], 'loop bias')
            result['loop_bias_'+origin] = one-back
        yield dict(gap_mm=1000*gap, fraction=f, quantity=quantity, **result)


def run(folder: Path):
    inputs()
    previous = archive()
    folder.mkdir()
    checks = dict(radius_m=RADIUS, nu=NU, gaussian=list(gaussian(release(GAPS[0]))),
                  geometry=[], laboratory=[], references=[])
    save_json(folder/'controls.json', checks)
    fine, summaries = {}, {}
    budgets, errors, comparisons = [], [], []
    for gap in GAPS:
        case = release(gap)
        for side in SIDES:
            for paired in (False, True):
                lab = FacingSection(case, paired)
                sections = {n: OrientedSection(gap, paired, side, n)
                            for n in (*VARIATIONS['source'], FINE.source)}
                section = sections[FINE.source]
                if not paired:
                    scale = section.vorticity(section.origin[None])[0, 1]
                meta = dict(gap_mm=1000*gap, side=side, paired=int(paired))
                offsets = {str(n): (s.basis @ (s.peak-s.origin)/A).tolist()
                           for n, s in sections.items()}
                checks['geometry'].append(dict(
                    **meta, **asdict(case), bounds=section.bounds, scale_s=scale,
                    line_mm=(1000*section.origin @ section.rotation).tolist(),
                    normal=section.normal_lab.tolist(), peak_offsets_a=offsets))
                save_json(folder/'controls.json', checks)
                for f in FRACTIONS:
                    groups = {}
                    for origin in ORIGINS:
                        rows = groups[origin] = {}
                        label = dict(**meta, fraction=f, origin=origin)
                        for name, row in variants(sections, origin, f, scale):
                            require(np.isfinite(list(row.values())).all(), 'nonfinite budget')
                            row['frame_x_max_mm'] = row.pop('x_max_mm')
                            rows[name] = row
                            budgets.append(dict(**meta, origin=origin, resolution=name, **row))
                            if name != 'fine':
                                continue
                            write_csv(folder/'budgets.csv', budgets)
                            verify_budget(row, GAMMA)
                            check = laboratory_check(section, lab, origin, scale, row)
                            checks['laboratory'].append(dict(**label, **check))
                            fine[gap, side, paired, f, origin] = row
                            references = {}
                            if side == 'facing':
                                references['R339'] = previous[gap*1000, paired, f, origin]
                            elif not paired:
                                references['opposite'] = fine[gap, 'facing', False, f, origin]
                            if not paired and gap != GAPS[0]:
                                references['placement'] = fine[GAPS[0], side, False, f, origin]
                            for source, ref in references.items():
                                checks['references'].append(dict(**label, source=source,
                                                                  **reference(row, ref)))
                        require(len(rows) == 11, 'missing refinement')
                    summary, breakdown = summarize(groups)
                    summaries[gap, side, paired, f] = summary
                    for origin, charges in breakdown.items():
                        for term, values in charges.items():
                            errors.append(dict(**meta, fraction=f, origin=origin, term=term, **values))
                    if side == 'far' and paired:
                        comparisons.extend(compare_sides(gap, f, summaries, fine))
                        write_csv(folder/'comparison.csv', comparisons)
                    write_csv(folder/'budgets.csv', budgets)
                    write_csv(folder/'uncertainty.csv', errors)
                    save_json(folder/'controls.json', checks)
                    print(gap, side, 'pair' if paired else 'isolated', f, summary[TOTAL], flush=True)
    require(len(budgets) == 528 and len(comparisons) == 18, 'incomplete archive')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
