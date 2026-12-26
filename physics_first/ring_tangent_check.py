"""R392. Zero-displacement translation derivative on the ten original velocity maps."""
import argparse
from collections import defaultdict
from pathlib import Path

from .ring_gain_inputs import frozen
from .ring_grid_check import verify_manifest
from .ring_outline_check import recover
from .ring_radius import require
from .ring_sides import SIDES
from .ring_tangent import controls
from .ring_tangent_compare import evaluate, inputs, summary
from .ring_tangent_weights import measure, resolve
from .ring_thresholds import write_csv

EXPECTED = dict(circles=64, identities=416, refinements=416, moments=96, weight_costs=32, radii=16,
                weights=1804, forward=2080, changes=160, uncertainty=40, vectors=160,
                sections=200, assignments=250, comparisons=3000, summary=18)


def run(folder: Path):
    folder.mkdir()
    verify_manifest('r392', 432)
    tables = defaultdict(list)
    tables['circles'] = list(controls())
    rims, _, samples = frozen()
    prior = inputs()
    prepared = {}
    for sample, row in samples:
        site = dict(case=row['case'], width_mm=row['width_mm'])
        patches, _ = recover(rims, sample, row)
        sides = {}
        for side in SIDES:
            key = sample.name, side
            patch = patches[side]
            if key not in prepared:
                require(sample.width == 0., 'point reference')
                prepared[key] = resolve(rims[side], sample, patch.fine, tables)
            sides[side] = measure(site, side, sample, patch, prepared[key], tables)
        evaluate(site, sides, prior, tables)
        print('Translation derivative', *site.values(), flush=True)
    tables['summary'] = list(summary(tables))
    require({k: len(v) for k, v in tables.items()} == EXPECTED, 'derivative inventory')
    for k, v in tables.items():
        write_csv(folder/(k+'.csv'), v)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
