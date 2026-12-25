"""Collect the seven R377 comparisons and the two archived gap controls."""
import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path

from . import ring_grid_check as grid
from .ring_fixed_controls import large_gap, scaling, small_gap
from .ring_fixed_endpoint import LABELS, one, verify
from .ring_fixed_transfer import compare, inputs, inventory, rule_for
from .ring_gap_width_check import manufactured
from .ring_map_check import saved_interval
from .ring_mixed import H
from .ring_radius import require
from .ring_radius_check import read, save_json
from .ring_thresholds import write_csv
from .ring_transfer import RELEASES


def controls(refs):
    raw = manufactured()
    tests = {k: raw[k] for k in ('modes', 'disk', 'axes', 'affine')}
    require(Counter(r['decision'] for r in read('r354/comparison.csv')) ==
            {'pass': 32, 'fail': 3, 'unresolved': 1}, 'earlier bilinear controls')
    for label, values in RELEASES.items():
        row = one('r366/comparison', label)
        verify(row, factor=refs.factor, effect=saved_interval(refs.exact[label], 'effect'))
        keys = ('gap_mm', 'core_mm', 'gamma_mm2_s', 'tilt_deg')
        require(row['decision'] == 'sufficient' and tuple(float(row[k]) for k in keys) == values,
                'release or matched-width decision')
    gaps = dict(gap_low=small_gap(refs), gap_high=large_gap(refs))
    return tests, gaps


def load(folder, label):
    """Reject missing files, incomplete comparisons and a mismatched release."""
    counts = inventory(label)
    expected = {k+'.csv' for k in counts} | {'controls.json'}
    require({p.name for p in folder.iterdir()} == expected, 'file inventory '+label)
    tables = {}
    for name, count in counts.items():
        with (folder/(name+'.csv')).open(newline='') as stream:
            records = list(csv.DictReader(stream))
        require(len(records) == count and all(r['release'] == label for r in records),
                label+' '+name)
        tables[name] = records
    charges = {float(r['additional_pct']) for r in tables['validation']}
    extra, = charges
    rule = rule_for(tables['endpoint'][0], tables['slopes'][0], extra)
    observations = []
    for row in tables['observations']:
        numeric = {k: float(row[k]) for k in ('width_mm', 'assumed_mm', 'lam')}
        observations.append(dict(row, **numeric))
    rebuilt = defaultdict(list)
    compare(label, rule, observations, rebuilt)
    for name in ('conditions', 'comparison', 'transfer'):
        for r, saved in zip(rebuilt[name], tables[name], strict=True):
            require({k: str(v) for k, v in r.items()} == saved, 'changed '+name)
    return tables, json.loads((folder/'controls.json').read_text())


def summarize(refs, label, source, lo, hi, slack, observations):
    """Preserve the distinction between an inconclusive limit and a direct miss."""
    ref = refs.exact[label]
    effect = saved_interval(ref, 'effect')
    gap, core, gamma, tilt = RELEASES[label]
    values = []
    for r in observations:
        require(r['release'] == label and float(r['assumed_mm']) == float(r['h_mm']) == H,
                'different correction or grid')
        verify(r, factor=refs.factor, effect=effect)
        direct = grid.compare(saved_interval(r, 'facing'), saved_interval(r, 'far'), refs.factor, ref)
        v = saved_interval(direct, 'pct')
        verify(r, pct=v, margin=saved_interval(direct, 'margin'))
        require(direct['decision'] == r['decision'] and lo <= v.low <= v.high <= hi,
                'observed error outside limits or changed decision')
        values.append(v)
    counts = Counter(r['decision'] for r in observations)
    require(slack <= 0 or not counts['fail'], 'direct miss with sufficient enclosure')
    known = one('r366/comparison', label)
    return dict(release=label, role=ref['role'], source=source, gap_mm=gap, core_mm=core,
        gamma_mm2_s=gamma, tilt_deg=tilt, h_mm=H, assumed_mm=H,
        low_all=lo, high_all=hi, worst=max(-lo, hi), slack=slack,
        enclosure='sufficient' if slack > 0 else 'inconclusive',
        direct_low=min(v.low for v in values), direct_high=max(v.high for v in values),
        direct_count=len(values), passes=counts['pass'], misses=counts['fail'],
        unresolved=counts['unresolved'], matched_low=float(known['low_lower']),
        matched_high=float(known['high_upper']), **grid.columns(factor=refs.factor, effect=effect))


def run(source: Path, folder: Path):
    refs = inputs()
    checks, gaps = controls(refs)
    tables = defaultdict(list)
    summary = {}
    for label in LABELS:
        data, checks[label] = load(source/label, label)
        row = data['transfer'][0]
        result = summarize(refs, label, 'r377', float(row['low_all']), float(row['high_all']),
                           float(row['slack']), data['observations'])
        require(result['enclosure'] == row['enclosure'] and
                result['misses'] == int(row['measured_misses']), 'decision')
        summary[label] = result
        for name, records in data.items():
            tables[name].extend(records)
    for label, study in (('gap_low', 'r374'), ('gap_high', 'r376')):
        summary[label] = summarize(refs, label, study, *gaps[label])
    tables['summary'] = [summary[k] for k in RELEASES]
    tables['scaling'] = scaling(refs, tables)
    folder.mkdir()
    save_json(folder/'controls.json', checks)
    for name, records in tables.items():
        write_csv(folder/(name+'.csv'), records)
    for r in tables['summary']:
        print(r['release'], r['low_all'], r['high_all'], r['slack'], r['enclosure'],
              'direct passes', r['passes'], 'of', r['direct_count'])
    print('tables', {k: len(v) for k, v in tables.items()})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='scratch containing seven release folders')
    parser.add_argument('directory', type=Path, help='new directory for combined evidence')
    args = parser.parse_args()
    run(args.source, args.directory)
