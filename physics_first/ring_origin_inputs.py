"""R415. Rebuild R414 from the bound inputs and check R413 at a shared origin."""
from fractions import Fraction as F

from . import ring_alignment_check as previous
from .ring_alignment_inputs import recover as earlier
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_origin import FIELDS, solve, state
from .ring_radius import require


def recover():
    verify_manifest('r415', 930)
    tables = previous.build(*earlier())
    for name, data in tables.items():
        for row, saved in zip(data, rows(414, name), strict=True):
            require({k: '' if v is None else str(v) for k, v in row.items()} == saved, 'R414 '+name)
    counts = {(r['problem'], r['case'], r['width_mm'], r['measurement'], r['horizontal'],
               r['state']): r for r in tables['states']}
    require(len(counts)==352 and len(tables['orders'])==56, 'R414 inventory')
    previous_counts = {(r['problem'], r['case'], r['width_mm'], r['measurement'], r['reference']): r
                       for r in rows(413,'summary') if r['readout']=='full'}
    for field in FIELDS:
        label = state(solve(F(4,5),field,'fixed',0))
        for summary in tables['summary']:
            key = tuple(str(summary[k]) for k in ('problem','case','width_mm','measurement'))
            h = summary['horizontal']
            old = previous_counts[*key, field if field!='gaps' else 'equal']
            now = counts[*key,h,label]
            require(int(old['orders' if h=='hidden' else 'shared_x']) == now['orders'], 'R413 at zero')
            require(old['shared_z']=='0', 'common grid conflict')
            if h=='hidden':
                require(int(old['disjoint'])==now['disjoint'], 'R413 disjoint')
            if field in ('equal','span','gaps'):
                require(now['orders']==0, 'R412 reference separation')
    return tables['orders'], tables['states'], tables['summary']
