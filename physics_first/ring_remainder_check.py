"""R393. Finite remainders on the same five recorded positions only."""
import argparse
from collections import defaultdict
from pathlib import Path

from .ring_gain_inputs import frozen
from .ring_grid_check import verify_manifest
from .ring_outline_check import recover
from .ring_radius import require
from .ring_remainder_compare import evaluate, references, summary
from .ring_remainder_controls import controls
from .ring_remainder_measure import FIXED, measure
from .ring_remainder_weights import resolve
from .ring_sides import SIDES
from .ring_thresholds import write_csv

SIZES = dict(circles=192, identities=832, refinements=1664, moments=384, weight_costs=128,
             radii=64, weights=7216, forward=8320, changes=640, uncertainty=160, moves=80,
             even=40, sections=200, assignments=250, comparisons=3000, summary=15)


def run(folder: Path):
    folder.mkdir()
    verify_manifest('r393', 461)
    tables = defaultdict(list)
    tables['circles'] = list(controls())
    prior = references()
    rims, _, samples = frozen()
    forms = {}
    for sample, row in samples:
        site = dict(case=row['case'], width_mm=row['width_mm'])
        patches, _ = recover(rims, sample, row)
        if sample.width == 0.:
            forms = {side: resolve(rims[side], sample, patches[side].fine, tables) for side in SIDES}
            placement = sample.name
        require(forms and sample.name == placement, 'point reference')
        parts = {side: {0: FIXED} for side in SIDES}
        for side in SIDES:
            for i, form in forms[side].items():
                old = prior['sections'][site['case'], site['width_mm'], side, '0', str(i)]
                meta = dict(**site, side=side, position=i)
                parts[side][i] = measure(meta, sample, patches[side], form, old, tables)
        evaluate(site, parts, prior, tables)
        print('Finite remainder', *site.values(), flush=True)
    tables['summary'] = list(summary(tables))
    require({k: len(v) for k, v in tables.items()} == SIZES, 'remainder inventory')
    for k, records in tables.items():
        write_csv(folder/(k+'.csv'), records)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
