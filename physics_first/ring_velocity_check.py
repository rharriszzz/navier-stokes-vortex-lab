"""R379. Deterministic velocity sensitivity on the ten existing 9 mm readings."""
import argparse
from collections import defaultdict
from pathlib import Path

import numpy as np

from .ring_grid import TAU
from .ring_radius import require
from .ring_radius_check import save_json
from .ring_thresholds import write_csv
from .ring_velocity_controls import disks
from .ring_velocity_readings import recover
from .ring_velocity_sites import placement


def run(folder: Path) -> None:
    folder.mkdir()
    tables, controls = defaultdict(list), {}
    study = recover(tables, controls)
    print('All seven R375 and six R376 direct tables reproduced.')
    tables['disk'] = disks(study.cases)
    for side, outline in study.rims.items():
        curve = outline.curves['peak', 'fine']
        points = curve.path(np.linspace(0., TAU, 257))[0]
        tables['outlines'].extend(dict(side=side, index=i, x_mm=x, z_mm=z)
                                  for i, (x, z) in enumerate(points))
    for case in study.cases:
        placement(study, case, tables)
        print(case.name, tables['gains'][-1]['norm_mm'], 'mm')
    expected = dict(recovery=13, disk=16, outlines=514, refinements=208, moments=48,
                    uncertainty=16, weights=902, gains=4, extrema=32, products=80,
                    velocities=2266, contrast=10, conditions=20, summary=10)
    require({key: len(rows) for key, rows in tables.items()} == expected, 'R379 inventory')
    for name, rows in tables.items():
        write_csv(folder/(name+'.csv'), rows)
    save_json(folder/'controls.json', controls)
    for row in tables['summary']:
        print(row['case'], row['width_mm'], row['outcome'], row['sufficient_mm_s'], 'mm/s')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
