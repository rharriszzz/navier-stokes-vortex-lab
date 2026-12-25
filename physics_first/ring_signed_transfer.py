"""R378. Transfer the same fixed inverse with signed one-direction derivatives."""
import argparse
from collections import defaultdict
from pathlib import Path

from . import ring_fixed_rate as rate, ring_fixed_transfer as fixed, ring_grid_check as grid
from . import ring_signed_axes as axes, ring_signed_remainder as remainder
from . import ring_signed_controls as controls, ring_signed_verify as verify
from .ring_average import release_patches
from .ring_contour_check import FINE
from .ring_fixed_readings import locations
from .ring_gap_point import total
from .ring_gap_width import FULL
from .ring_gap_width_check import geometry
from .ring_map_check import saved_interval
from .ring_mean_bound_check import probes
from .ring_mixed import ORDER
from .ring_radius import require
from .ring_sides import SIDES
from .ring_thresholds import write_csv
from .ring_transfer import outlines

COUNTS = dict(recovery=23, geometry=4, lengths=24, remainder=128, refinements=52, sensitivity=4,
              charges=8, mode_charges=480, probes=120, budgets=128, uncertainty=8,
              reconstruction=64, integrals=16, centered=16, signed=32, residual_limits=1,
              sectors=128, ranges=2, slopes=1, checks=40, comparison=5, conditions=4, transfer=1)


def slopes(label, scale, sides, responses, previous, tables):
    """Combine the 32 common width controls with the two signed phase ranges."""
    residual = defaultdict(list)
    lower, upper = rate.contrast(label, scale, sides, residual)
    tables['signed'].extend(residual['signed'])
    tables['residual_limits'].extend(residual['slopes'])
    x, z = [axes.contrast(label, d, responses, scale, tables) for d in range(2)]
    allowance = total(x[2], z[2])
    d = total(lower, x[0], z[0], subtract=(allowance,))
    e = total(upper, x[1], z[1], allowance)
    old = previous['slopes'][0]
    a, b = [saved_interval(old, k) for k in ('lower', 'upper')]
    require(d.value <= e.value and d.low <= b.high and e.high >= a.low, 'disjoint derivatives')
    tables['slopes'].append(dict(release=label, index=FULL, **grid.columns(
        previous_low=a, previous_high=b, residual_low=lower, residual_high=upper,
        x_low=x[0], x_high=x[1], z_low=z[0], z_high=z[1], allowance=allowance, lower=d, upper=e)))
    return d, e


def transfer(label, previous, slope, tables):
    """Move only the polynomial. Keep R377's value charges and check each reading."""
    extra, = {float(r['additional_pct']) for r in previous['validation']}
    rule = fixed.rule_for(previous['endpoint'][0], slope, extra)
    before = previous['transfer'][0]
    require(rule.lower == saved_interval(before, 'square_lower')
            and rule.upper == saved_interval(before, 'square_upper'), 'changed full-square charges')
    current = fixed.compare(label, rule, controls.observations(previous), tables)
    for old, new in zip(previous['conditions'], tables['conditions'], strict=True):
        require((old['side'], int(old['lam'])) == (new['side'], new['lam']), 'margin identity')
        if new['lam'] == 1:
            require({k: str(v) for k, v in new.items()} == old, 'full-square margins')
    return current


def run(label: str, original: Path, folder: Path):
    refs = controls.inputs()
    previous, record = controls.recover(refs, label, original)
    tables = defaultdict(list, recovery=record)
    scale = saved_interval(previous['endpoint'][0], 'scale')
    sites = locations(label)[1]
    checks = dict(geometry=[], direct=[], patches=[])
    rims = {o.side: o for o in outlines(refs, label, checks)}
    sources = {s: release_patches(o, FINE.source) for s, o in rims.items()}
    for side in SIDES:
        checks['patches'].append(probes(rims[side], sources[side]))
        geometry(rims[side], tables)
    fixed.verify_geometry(label, checks)
    print(label, 'reproduced R377, geometry and patches checked', flush=True)
    sides, responses = {}, {}
    for side in SIDES:
        o = rims[side]
        groups, error = remainder.measure(o, sources[side], previous, tables)
        sides[side] = groups['peak'], error
        print(label, side, 'residual sums and refinements checked', flush=True)
        response = responses[side] = axes.measure(o, sources[side], sites, tables)
        verify.reconstruct(o, sources[side][FINE.source, ORDER], groups, response, error,
                           sites, previous, tables)
        print(label, side, 'signed series, splits and centered products checked', flush=True)
    bounds = slopes(label, scale, sides, responses, previous, tables)
    verify.contrasts(label, sites, scale, {s: sides[s][1] for s in SIDES}, bounds, tables)
    row = transfer(label, previous, tables['slopes'][0], tables)
    counts = {k: len(v) for k, v in tables.items()}
    require(counts == COUNTS, 'incomplete comparison '+str(counts))
    folder.mkdir()
    for name, records in tables.items():
        write_csv(folder/(name+'.csv'), records)
    print(label, 'derivative', bounds[0].low, bounds[1].high)
    print(label, 'signed error', row['low_all'], row['high_all'], 'strict slack', row['slack'],
          row['enclosure'], 'measured misses', row['measured_misses'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('release', choices=controls.LABELS)
    parser.add_argument('original', type=Path, help='repeated R377 release directory')
    parser.add_argument('directory', type=Path, help='new directory for this release')
    args = parser.parse_args()
    run(args.release, args.original, args.directory)
