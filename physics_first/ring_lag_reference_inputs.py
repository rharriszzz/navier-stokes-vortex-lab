"""R438. Check the R437 reconstruction, then reopen the verified inputs.

The full rebuild and the new comparison run in separate, bounded processes.
Only named, manifest-bound files cross that boundary. No cached solver state
or serialized Python objects are needed.
"""
import argparse
from pathlib import Path

from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_lag_inputs import review
from .ring_radius import require
from .ring_thresholds import write_csv


def fields(record):
    """Serialize exactly as in the archived CSV files, including blanks."""
    return {k: '' if v is None else str(v) for k, v in record.items()}


def _certificates():
    scalar = {
        'geometry': ('geometry', 'known_x'),
        'profiles': ('profile', 'pattern'),
        'groups': ('id', 'eligible_orders', 'eligible_comparisons', 'orders', 'disjoint'),
        'by_map': ('pattern',),
    }
    tables = {}
    for name, columns in scalar.items():
        records = rows(432, name)
        for row in records:
            for key in columns:
                row[key] = int(row[key])
        tables[name] = records
    require(tuple(map(len, tables.values())) == (7, 189, 3344, 8976), 'R432 certificates')
    return tables


def recover():
    """Use only the data verified by reconstruct() in the preceding replay."""
    verify_manifest('r438', 1621)
    orders, geometry = review()  # All 31,230 order IDs before positional filtering.
    require({o['number']: o['circulation_link'] for o in orders if o['circulation_link']}
            == {13285: 76, 16435: 76, 19375: 69}, 'R437 Narrow links')
    return orders, geometry, _certificates()


def reconstruct(folder: Path):
    """Rebuild every R437 field from the original map chain, then check the reload."""
    from . import ring_lag_bias_check as previous

    verify_manifest('r438', 1621)
    inputs, certificates, earlier = previous.recover()
    tables = previous.build(inputs, certificates, earlier)
    require(len(tables) == 26 and sum(map(len, tables.values())) == 284273, 'R437 inventory')
    for name, records in tables.items():
        for row, saved in zip(records, rows(437, name), strict=True):
            require(fields(row) == saved, 'R437 ' + name)
    orders, geometry, reopened = recover()
    require((orders, geometry) == inputs[:2], 'reopened order or geometry')
    for name, records in reopened.items():
        for row, original in zip(records, certificates[name], strict=True):
            require(fields(row) == fields(original), 'reopened R432 ' + name)
    print('Reconstructed 26 R437 tables with 284273 rows and checked the R432 certificates.')
    folder.mkdir()
    for name, records in tables.items():
        write_csv(folder/(name+'.csv'), records)
        print(name, len(records))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    reconstruct(parser.parse_args().folder)
