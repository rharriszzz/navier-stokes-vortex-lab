"""R389. Direct comparison of displaced positions on the same ten velocity maps."""
import argparse
from collections import defaultdict
from pathlib import Path

from .ring_agreement_check import index, sections
from .ring_gain_inputs import frozen
from .ring_grid_check import verify_manifest
from .ring_outline_check import recover
from .ring_radius import require
from .ring_radius_check import read
from .ring_secant_compare import comparisons, measure, summary
from .ring_secant_controls import circles
from .ring_secant_weights import resolve
from .ring_sides import SIDES
from .ring_thresholds import write_csv

EXPECTED = dict(circles=192, weights=5412, identities=1248, refinements=1248, moments=288,
                radii=48, weight_costs=96, sections=240, comparisons=3000, summary=18)


def run(folder: Path):
    folder.mkdir()
    verify_manifest('r389', 367)
    tables = defaultdict(list)
    tables['circles'] = list(circles())
    rims, scale, samples = frozen()
    earlier = [index(read(f'r{stage}/comparisons.csv'), 'case width_mm first second model')
               for stage in (387, 388)]
    readings = index(read('r388/readings.csv'), 'case width_mm index')
    prepared = {}
    for sample, row in samples:
        site = dict(case=sample.name, width_mm=sample.width)
        patches, _ = recover(rims, sample, row)
        maps = sections(site)
        for side in SIDES:
            key = sample.name, side
            patch = patches[side]
            if key not in prepared:
                prepared[key] = resolve(rims[side], sample, patch.fine, tables)
            measure(dict(**site, side=side), patch, prepared[key], maps, tables)
        comparisons(site, row, scale, maps, tables, *earlier, readings)
        print('Direct', sample.name, sample.width, flush=True)
    tables['summary'] = list(summary(tables['comparisons']))
    require({k: len(v) for k, v in tables.items()} == EXPECTED, 'direct inventory')
    for k, rows in tables.items():
        write_csv(folder/(k+'.csv'), rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
