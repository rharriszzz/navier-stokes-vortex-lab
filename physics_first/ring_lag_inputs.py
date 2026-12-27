"""Recover R418, then recheck every R405 order against direct directions and R411."""
from . import ring_mismatch_check as previous
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_lag import AXES, directions, horizontal_pairs, patterns
from .ring_mismatch_inputs import recover as earlier
from .ring_movements_check import vector
from .ring_radius import require


def review():
    endpoints = {int(r['geometry']): r for r in rows(405, 'bounds')}
    observed = {int(r['geometry']): r for r in rows(411, 'geometry')}
    require(len(endpoints) == len(observed) == 3290, 'geometries')
    orders, pairs = [], {}
    total, links = 0, 0
    for e in rows(405, 'orders'):
        total += 1
        g = int(e['geometry'])
        r = endpoints[g]
        require(int(e['number']) == total and e['order'] == r['order']
                and e['problem'] == r['problem'], 'signed order')
        i, j, k, l = (int(r[t]) for t in ('first_a', 'second_a', 'first_b', 'second_b'))
        pair = (i, j, l, k) if r['order'] == 'both' else (i, j, k, l)
        prior = observed[g]
        require(pair == tuple(int(prior[t]) for t in ('start_a', 'end_a', 'start_b', 'end_b')),
                'reversal')
        links += bool(e['circulation_link'])
        require(directions(pair) == bool(int(prior['signs_agree'])), 'sign filter')
        if not directions(pair):
            continue
        require(e['problem'] == 'pairs' and pairs.setdefault(g, pair) == pair, 'pair identity')
        xs = horizontal_pairs(pair)
        require(xs in (AXES, ('AB',), ('AC',)) and patterns(pair), 'movement counts')
        row = {k: int(e[k]) for k in ('number', 'geometry', 'alert', 'accurate')}
        row.update({k: e[k] for k in ('problem', 'case', 'width_mm', 'order', 'products')})
        row.update(circulation_link=int(e['circulation_link']) if e['circulation_link'] else None,
                   start_a=pair[0], end_a=pair[1], start_b=pair[2], end_b=pair[3],
                   known_x=int('AA' in xs), x_pairs=vector(xs), z_patterns=vector(patterns(pair)))
        orders.append(row)
    require((total, links, len(orders), len(pairs)) == (31230, 426, 66, 7), 'order inventory')
    require({r['number'] for r in orders} == {int(r['number']) for r in rows(412, 'residuals')},
            'R412 identities')
    return orders, pairs


def recover():
    verify_manifest('r419', 1011)
    inputs = earlier()
    tables = previous.build(*inputs)
    require(len(tables) == 6 and sum(map(len, tables.values())) == 3304, 'R418 inventory')
    for name, data in tables.items():
        for row, saved in zip(data, rows(418, name), strict=True):
            require({k: '' if v is None else str(v) for k, v in row.items()} == saved, 'R418 ' + name)
    require(all(not row['geometries'] for row in tables['results'] if row['radius'] == 0),
            'R418 exact centers')
    old, summary = inputs[:2]
    orders, pairs = review()
    previous_ids = {r['number']: r for r in old}
    for row in orders:
        if row['number'] in previous_ids:
            prior = previous_ids[row['number']]
            require(all(row[k] == prior[k] for k in row if k != 'z_patterns'), 'R414 order')
    return orders, pairs, summary, set(previous_ids)
