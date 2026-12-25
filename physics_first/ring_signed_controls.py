"""Bind the three R378 releases to the reproduced R377 tables and controls."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

from . import ring_fixed_check as previous, ring_fixed_transfer as fixed
from . import ring_slope_axes as axes, ring_slope_verify as zero, ring_true_width as true
from .ring_fixed_endpoint import one, rows
from .ring_gap_width import FULL
from .ring_gap_width_check import manufactured
from .ring_grid_check import verify_manifest
from .ring_mixed import H
from .ring_mixed_check import cuts
from .ring_phase import AxisCuts
from .ring_radius import require
from .ring_radius_check import EVIDENCE, read, save_json
from .ring_transfer import RELEASES
from .ring_width_bound import moments

OPEN = {'core_low': ('lower', 'upper'), 'tilt_low': ('upper',), 'tilt_high': ('lower',)}
LABELS = tuple(OPEN)


def inputs():
    verify_manifest('r378', 214)
    refs = fixed.inputs()
    require(FULL == 2 and H == .5 and true.RATE == 31, 'width conventions')
    summary = read('r377/summary.csv')
    require(tuple(r['release'] for r in summary) == tuple(RELEASES)
            and tuple(r['release'] for r in summary if r['enclosure'] != 'sufficient') == LABELS,
            'earlier six decisions')
    for label in LABELS:
        require(refs.cases[label].gap == .008 and RELEASES[label][0] == 8, 'gap')
    return refs


def verified(name, records):
    prior = read(name+'.csv')
    require([{k: str(v) for k, v in r.items()} for r in records] == prior, 'changed '+name)
    return len(records)


def controls():
    """Regenerate the shared mode and zero-width controls, including the old raw comparison."""
    inputs()
    data = manufactured()
    earlier = json.loads((EVIDENCE/'r377/controls.json').read_text())
    tests = {key: data[key] for key in ('modes', 'disk', 'axes', 'affine')}
    require(json.loads(json.dumps(tests, allow_nan=False)) == {k: earlier[k] for k in tests},
            'manufactured checks')
    counts = {name: verified(name, records) for name, records in (
        ('r373/modes', true.catalogue()[2]), ('r373/coefficients', true.catalogue()[3]),
        ('r373/weights', true.product_matrix()[1]), ('r374/differences', axes.differences()[1]))}
    source, curve = zero.fixture()
    original = axes.remainder(moments(source, curve, 2048))
    arcs = {phase: cuts(curve, phase, AxisCuts()) for phase in zero.PHASES}
    exact, local = zero.fixture_checks(source, curve, original, arcs)
    counts['r374/fixture'] = verified('r374/fixture', exact)
    counts['r374/integration'] = verified('r374/integration', local)
    failures = [r['index'] for r in local if not r['raw_inside'] and r['independent']
                and r['phase_x'] == .03125 and r['order'] == 12]
    require(failures == [0, 1], 'lost original subtraction diagnostic')
    return dict(reproduced=counts, original_raw_outside=failures, **tests)


def observations(data):
    fields = ('width_mm', 'assumed_mm', 'lam')
    return [dict(row, **{k: float(row[k]) for k in fields}) for row in data['observations']]


def recover(refs, label, folder: Path):
    """Check every per-release field, including direct controls and integrated derivatives."""
    require(label in LABELS, 'expected one of three open releases')
    data, checks = previous.load(folder, label)
    manifest = []
    for name, records in data.items():
        require(records == rows('r377/'+name, label), 'changed R377 '+name)
        digest = sha256((folder/(name+'.csv')).read_bytes()).hexdigest()
        manifest.append(dict(release=label, table=name, rows=len(records), sha256=digest))
    require(checks == json.loads((EVIDENCE/'r377/controls.json').read_text())[label],
            'changed R377 geometry or grids')
    manifest.append(dict(release=label, table='controls.json', rows=1,
                         sha256=sha256((folder/'controls.json').read_bytes()).hexdigest()))
    old = data['transfer'][0]
    summary = previous.summarize(refs, label, 'r377', float(old['low_all']), float(old['high_all']),
                                 float(old['slack']), data['observations'])
    require({k: str(v) for k, v in summary.items()} == one('r377/summary', label), 'R377 summary')
    open_margins = [(r['side'], int(r['lam'])) for r in data['conditions'] if r['resolved'] == 'False']
    require(open_margins == [(side, 0) for side in OPEN[label]] and summary['passes'] == 5,
            'prior margins or observations')
    return data, manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    result = controls()
    save_json(args.output, result)
    print('Matched synthetic controls and previous rows', result['reproduced'])
