"""R394. Recompute the circulation warning and check both tests of slowing."""
import argparse
from collections import defaultdict
from pathlib import Path

from .ring_gain_inputs import frozen
from .ring_grid_check import verify_manifest
from .ring_outline_check import recover
from .ring_radius import require
from .ring_sides import SIDES
from .ring_signal import controls
from .ring_signal_compare import comparisons, edges, references, summary, transitions
from .ring_signal_measure import measure_section, resolve, verify
from .ring_thresholds import write_csv

EXPECTED = dict(circles=336, geometry=12, slope_forward=2080, slope_changes=160,
                slope_uncertainty=40, forward=8320, changes=640, uncertainty=160,
                moves=80, sections=200, assignments=250, comparisons=3000,
                summary=16, transitions=54)


def run(folder: Path):
    folder.mkdir()
    verify_manifest('r394', 493)
    tables = defaultdict(list)
    tables['circles'] = list(controls())
    prior = references()
    rims, scale, samples = frozen()
    geometry = {k: defaultdict(list) for k in (392, 393)}
    forms = {}
    for sample, row in samples:
        site = dict(case=row['case'], width_mm=row['width_mm'])
        patches, _ = recover(rims, sample, row)
        if sample.width == 0.:
            forms = {s: resolve(rims[s], sample, patches[s].fine, geometry) for s in SIDES}
            placement = sample.name
        require(forms and sample.name == placement, 'missing point reference')
        data = {}
        for side in SIDES:
            slopes, parts = measure_section(site, side, sample, patches[side], forms[side],
                                            prior['initial'], tables)
            data[side] = edges(site, side, slopes, parts, prior, tables)
        comparisons(site, row, scale, data, prior, tables)
        print('Checked circulation and slowing', *site.values(), flush=True)
    tables['geometry'] = [row for stage, audit in geometry.items() for row in verify(audit, stage)]
    tables['summary'] = list(summary(tables))
    tables['transitions'] = list(transitions(tables['comparisons']))
    require({k: len(v) for k, v in tables.items()} == EXPECTED, 'signal inventory')
    for name, records in tables.items():
        write_csv(folder/(name+'.csv'), records)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
