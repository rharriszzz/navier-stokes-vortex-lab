"""R414. Reconstruct R413 and check the reduction to two vertical phase pairs."""
from . import ring_hidden_check as previous
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_hidden import PATTERNS
from .ring_hidden_inputs import comparison, groups, recover as earlier
from .ring_radius import require


def recover():
    verify_manifest('r414', 909)
    inputs = earlier()
    entries = inputs[0]
    tables = previous.build(*inputs)
    for name, data in tables.items():
        for row, saved in zip(data, rows(413, name), strict=True):
            require({k: '' if v is None else str(v) for k, v in row.items()} == saved, 'R413 '+name)
    full = {r['number']: r for r in tables['conflicts']
            if r['reference']=='none' and r['readout']=='full'}
    baseline = [r for r in tables['summary'] if r['reference']=='none' and r['readout']=='full']
    scenarios = {r['scenario']:r for r in tables['scenarios']}
    require(len(full)==56 and len(baseline)==44, 'R413 full-count coverage')
    for r in full.values():
        x = r['x_pairs'].split()
        z = r['z_pairs']
        require(z in ('AB','AC') and (x == [a+b for a in PATTERNS for b in PATTERNS]
                or x in (['AB'],['AC'])), 'unexpected phase product')
        valid = [scenarios[int(v)] for v in r['scenarios'].split()]
        require({(q['grid_a'], q['grid_b']) for q in valid} ==
                {(pair[0]+z[0], pair[1]+z[1]) for pair in x}, 'non-Cartesian phase set')
        require(all(q['steps_a']==q['steps_b'] for q in valid), 'step control')
    return entries, full, baseline
