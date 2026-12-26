"""R384. Bind R383 section integrals and their costs to the original grid."""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F

import numpy as np

from .ring_direction_forward import AGREE, NORMAL
from .ring_gain import components, product_budget
from .ring_gain_forward import discrepancy
from .ring_mixed import FLOOR
from .ring_outline_difference import step
from .ring_outline_geometry import OFFSETS, ZERO, labels, windows
from .ring_outline_measure import PRIMARY, Measurement
from .ring_outline_weights import geometry
from .ring_radius import require
from .ring_radius_check import read
from .ring_shear_inputs import saved
from .ring_velocity_margins import outward
from .ring_velocity_weights import gather, integrated, node_keys, projected


@dataclass
class Layout:
    forms: dict
    weights: dict
    divided: dict


def bind_weights(rows, keys):
    """Read signed peak weights W and divided weights Q, including zero entries."""
    parts = {}, {}
    for r in rows:
        address = int(r['i']), int(r['j'])
        require(address not in parts[0], 'duplicate outline address')
        for vector, prefix in zip(parts, ('w', 'q'), strict=True):
            vector[address] = tuple(float(r[prefix+c]) for c in ('x', 'z'))
    require(parts[0] and parts[0].keys() == parts[1].keys() == set(keys), 'missing outline address')
    return parts


def layout(outline, sample, grid) -> Layout:
    """Recheck all native stencils and cuts before integrating either patch."""
    meta = dict(case=sample.name, side=outline.side)
    checks = defaultdict(list)
    forms = geometry(outline, grid, meta, checks)
    support = [r for r in read('r383/support.csv') if all(r[k] == v for k, v in meta.items())]
    require([{k: str(v) for k, v in r.items()} for r in checks['support']] == support,
            'changed native support')
    keys = node_keys(grid, sample.phase)
    rows = [r for r in read('r383/weights.csv') if all(r[k] == v for k, v in meta.items())]
    require(len(rows) == len(keys)*len(OFFSETS), 'weight inventory')
    weights, divided = {}, {}
    for off, form in forms.items():
        group = [r for r in rows if (int(r['dx_um']), int(r['dz_um'])) == off]
        archived, divided[off] = bind_weights(group, keys)
        weights[off] = {}
        for key in form.shared:
            split = form.paths[key]
            project = integrated if key[1] == 'fine' else projected
            w = gather(keys, project(split.rim, grid, split.edges))
            if key == PRIMARY:
                require(all(np.array_equal(w[k], archived[k]) for k in keys), 'changed peak weights')
                w = archived
            weights[off][key] = w
    return Layout(forms, weights, divided)


def costs(meta, off, patch, vectors, item, base):
    """Keep the R383 product, forward and node charges before pairing sides."""
    row = saved('r383/uncertainty', **meta)
    speed = float(np.max(np.abs(patch.fine.u)))
    node = float(patch.nodes['full_charge'])
    require((speed, patch.radius, node) == tuple(float(row[k]) for k in
            ('speed', 'velocity_error', 'node')), 'velocity charges')
    for prefix, w in [('', item.weights[PRIMARY]), ('divided_', vectors.divided[off])]:
        norm = sum(abs(F(v)) for pair in w.values() for v in pair)
        radius = float(row[prefix+'radius'])
        require(norm == F(row[prefix+'norm']) and (radius >= FLOOR or (prefix and off == ZERO)),
                'weight norm or floor')
        product = product_budget(norm, radius, speed, patch.radius, node if radius else 0.)
        require(all(float(row[prefix+k]) == v for k, v in product.items()), 'product budget')
    item.forward_cost = float(row['forward_cost'])
    item.absolute_cost = float(row['endpoint'])
    item.paired_cost = float(row['paired_cost'])
    item.separate_cost = float(row['separate_cost'])
    require(item.forward_cost >= max(FLOOR, float(row['original_cost'])) and
            item.absolute_cost == max(item.forward_cost, float(row['product_cost']),
                                      float(row['prior'])), 'endpoint charges')
    if off == ZERO:
        require(item.paired_cost == item.separate_cost == 0., 'nonzero identity cost')
        return
    extra = [float(row[k]) for k in ('divided_error', 'common_error')]
    require(float(row['divided_radius']) >= 2*FLOOR and
            F(float(row['paired_product'])) >= abs(step(off)[1])*F(float(row['divided_product_cost'])),
            'divided cost')
    require(item.paired_cost == outward(base.forward_cost, item.forward_cost,
            float(row['paired_product']), 2*node, *extra) and
            item.separate_cost == outward(base.absolute_cost, item.absolute_cost),
            'section charges')


def sections(sample, side, patch, vectors):
    """Retain each side's own origin, orientation, displacement and sensitivities."""
    result = {}
    for off in OFFSETS:
        meta = dict(case=sample.name, width_mm=sample.width, side=side, **labels(off))
        expected = saved('r383/windows', **meta)
        current = windows(patch.fine, sample.phase, sample.width, off)
        require(all(expected[k] == str(v) for k, v in current.items()), 'changed sampling window')
        item = result[off] = Measurement(weights=vectors.weights[off])
        for key, w in item.weights.items():
            old = saved('r383/integrals', **meta, origin=key[0], method=key[1])
            x, z = components(w, patch.velocity)
            require(int(old['sign']) == NORMAL[side] and (x, z) == (F(old['x']), F(old['z'])),
                    'signed section product')
            item.net[key] = F(old['x'])+F(old['z'])
            item.common[key] = float(old['common'])
            item.direct[key] = float(old['net'])
            item.shared[key] = float(old['shared_net'])
            delta = item.net[key]-result[ZERO].net[key]
            require(delta == F(old['delta']), 'changed section difference')
            discrepancy(delta, item.common[key], AGREE)
        costs(meta, off, patch, vectors, item, result[ZERO])
    return result
