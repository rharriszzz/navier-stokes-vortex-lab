"""Check and collect three R378 releases. Carry forward the other six decisions."""
import argparse
from collections import defaultdict
import csv
import json
from pathlib import Path

from . import ring_signed_controls as controls, ring_signed_transfer as study
from .ring_fixed_check import summarize
from .ring_gap_point import total
from .ring_gap_width import FULL
from .ring_map_check import saved_interval
from .ring_offsets import DIRECTIONS
from .ring_radius import require
from .ring_radius_check import EVIDENCE, read, save_json
from .ring_thresholds import write_csv


def text_rows(records):
    return [{k: str(v) for k, v in r.items()} for r in records]


def load(folder, label):
    require(label in controls.LABELS, 'wrong release')
    expected = {k+'.csv' for k in study.COUNTS}
    require({p.name for p in folder.iterdir()} == expected, 'file inventory '+label)
    data = {}
    for name, size in study.COUNTS.items():
        with (folder/(name+'.csv')).open(newline='') as f:
            rows = list(csv.DictReader(f))
        require(len(rows) == size and all(r['release'] == label and int(r.get('index', FULL)) == FULL
                                         and None not in r and None not in r.values() for r in rows),
                'record identity '+label+' '+name)
        data[name] = rows
    return data


def check_slopes(data):
    """Reassemble both derivative limits independently from the archived ranges."""
    remaining, = data['residual_limits']
    rate, = data['slopes']
    x, z = data['ranges']
    require((x['axis'], z['axis']) == DIRECTIONS, 'expected x and z')
    allowance = total(*(saved_interval(r, 'allowance') for r in (x, z)))
    require(allowance == saved_interval(rate, 'allowance'), 'axis charges')
    for key, term in (('lower', 'low_pct'), ('upper', 'high_pct')):
        pieces = [saved_interval(remaining, key), saved_interval(x, term), saved_interval(z, term)]
        value = total(*pieces, subtract=(allowance,)) if key == 'lower' else total(*pieces, allowance)
        require(value == saved_interval(rate, key), 'changed derivative '+key)
    return rate


def collect(refs, label, folder, tables):
    prior, record = controls.recover(refs, label, folder/'original'/label)
    data = load(folder/'signed'/label, label)
    require(text_rows(record) == data['recovery'], 'prior data changed')
    rate = check_slopes(data)
    rebuilt = defaultdict(list)
    result = study.transfer(label, prior, rate, rebuilt)
    for name, records in rebuilt.items():
        require(text_rows(records) == data[name], 'changed '+name)
    summary = summarize(refs, label, 'r378', result['low_all'], result['high_all'],
                        result['slack'], prior['observations'])
    require(result['enclosure'] == summary['enclosure']
            and result['measured_misses'] == summary['misses'], 'decision')
    for name, records in data.items():
        tables[name].extend(records)
    old, = prior['transfer']
    tables['changes'].append(dict(release=label, old_d=old['low_d'], old_e=old['high_e'],
        new_d=result['low_d'], new_e=result['high_e'], old_low=old['low_all'],
        old_high=old['high_all'], new_low=result['low_all'], new_high=result['high_all'],
        old_slack=old['slack'], new_slack=result['slack'], previous=old['enclosure'],
        current=result['enclosure'], direct_low=summary['direct_low'], direct_high=summary['direct_high']))
    return summary


def run(source: Path, folder: Path):
    refs = controls.inputs()
    tests = json.loads((source/'controls.json').read_text())
    old = json.loads((EVIDENCE/'r377/controls.json').read_text())
    require(all(tests[k] == old[k] for k in ('modes', 'disk', 'axes', 'affine'))
            and tests['reproduced']['r374/fixture'] == 6 and tests['reproduced']['r374/integration'] == 36
            and tests['original_raw_outside'] == [0, 1], 'shared controls')
    tables = defaultdict(list)
    results = {k: collect(refs, k, source, tables) for k in controls.LABELS}
    for original in read('r377/summary.csv'):
        label = original['release']
        row = results.get(label, original)
        for key in ('factor', 'effect', 'direct_low', 'direct_high', 'direct_count',
                    'passes', 'misses', 'unresolved', 'matched_low', 'matched_high'):
            require(str(row[key]) == original[key], 'changed reference or observation')
        tables['summary'].append(row)
        print(label, row['low_all'], row['high_all'], row['slack'], row['enclosure'])
    folder.mkdir()
    save_json(folder/'controls.json', tests)
    for name, rows in tables.items():
        write_csv(folder/(name+'.csv'), rows)
    print('Combined', {name: len(rows) for name, rows in tables.items()})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('directory', type=Path)
    args = parser.parse_args()
    run(args.source, args.directory)
