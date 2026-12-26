"""R391. Evaluate finite changes independently on the two sides and both axes."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from .ring_agreement_check import index
from .ring_direction import down
from .ring_direction_forward import AGREE, METHODS
from .ring_far import ORIGINS
from .ring_flight import MODELS, SPEED, Observation
from .ring_flight_check import rows
from .ring_gain_forward import discrepancy
from .ring_grid_check import verify_manifest
from .ring_loop import RESOLVED, strict_sign
from .ring_mixed import upper
from .ring_outline_geometry import OFFSETS
from .ring_parity import (AXES, POSITIONS, decompose, direction, report, responses, rotate,
                          split, stronger)
from .ring_radius import require
from .ring_retrace import COMPARISONS
from .ring_sides import SIDES
from .ring_thresholds import write_csv


def obs(r):
    return Observation(F(r['observed']), *(F(r[k]) for k in MODELS))


def examples():
    """Both signs and nonzero even terms, with a constant removed before splitting."""
    e = F(1, 10**8)
    for linear, quadratic, base in product((-7, 0, 7), (-3, 0, 3), (-500, 0, 300)):
        def value(x):
            return F(base+linear*x+quadratic*x*x)

        def change(i, j):
            return Observation(value(j)-value(i), e, 2*e, 3*e)
        axis = split(change(0, -1), change(0, 1), change(-1, 1))
        require((axis.odd.value, axis.even.value) == (linear, quadratic), 'manufactured symmetry')
        yield dict(linear=linear, quadratic=quadratic, base=base, odd=axis.odd.value,
                   even=axis.even.value, odd_sign=direction(axis.odd), even_sign=direction(axis.even),
                   larger=stronger(axis.odd, axis.even, 'direct'))


def halves(site, side, records, raw, tables):
    key = site['case'], site['width_mm'], side
    axes = []
    for name, (i, j) in zip(AXES, POSITIONS, strict=True):
        refs = [obs(records[*key, str(a), str(b)]) for a, b in ((0, i), (0, j), (i, j))]
        axis = split(*refs)
        axes.append(axis)
        for m in MODELS:
            for tag, value in (('odd', axis.odd), ('even', axis.even)):
                tables['components'].append(dict(**site, side=side, axis=name, model=m, part=tag,
                                                  **report(value, m)))
        for origin, method in product(ORIGINS, METHODS):
            def get(k):
                x, z = OFFSETS[k]
                r = raw[*key, str(x), str(z), origin, method]
                return F(r['x'])+F(r['z']), F(float(r['net']))
            zero, minus, plus = [get(k) for k in (0, i, j)]
            odd = [(a-b)/2 for a, b in zip(plus, minus, strict=True)]
            even = [(a+b)/2-c for a, b, c in zip(plus, minus, zero, strict=True)]
            if (origin, method) == ('peak', 'fine'):
                require((odd[0], even[0]) == (axis.odd.value, axis.even.value), 'changed primary')
            tables['paths'].append(dict(**site, side=side, axis=name, origin=origin, method=method,
                odd=odd[0], even=even[0], odd_error=discrepancy(*odd, AGREE),
                even_error=discrepancy(*even, AGREE), odd_change=discrepancy(odd[0], axis.odd.value),
                even_change=discrepancy(even[0], axis.even.value)))
    return axes


def projections(site, vectors, tables):
    for source, (x, z) in vectors.items():
        axial, transverse = rotate(x, z)
        for m, (tag, response) in product(MODELS, [('x', x), ('z', z), ('flight', axial),
                                                  ('perpendicular', transverse)]):
            target = SPEED if tag == 'flight' and source != 'mean' else F(0)
            test = strict_sign(response.value-target, getattr(response, m))
            tables['vectors'].append(dict(**site, source=source, axis=tag, model=m,
                **report(response, m), target=target, against_target=test['sign']))


def evaluate(site, inputs, tables):
    axes = {s: halves(site, s, inputs['sections'], inputs['integrals'], tables) for s in SIDES}
    vectors = responses(axes['facing'], axes['far'])
    projections(site, vectors, tables)
    for i, j in ((0, 0), *COMPARISONS):
        rel, mean, parts = decompose(i, j, axes, vectors)
        table = 'assignments' if i == 0 else 'comparisons'
        key = site['case'], site['width_mm'], str(i), str(j)
        before = inputs[table][key]
        actual = obs(before)
        require(parts['total'].value == actual.value and
                rel == (int(before['dx_um']), int(before['dz_um'])), 'tracing reconstruction')
        require((rel == (0, 0)) == (before['model_sign'] == 'zero'), 'unexpected cancellation')
        result = dict(**site, first=i, second=j, relative_x=rel[0], relative_z=rel[1],
                      mean_x=mean[0], mean_z=mean[1], observed=actual.value)
        for k, v in parts.items():
            if k != 'total':
                result[k] = v.value
            result[k+'_cost'] = v.direct
            result[k+'_sign'] = direction(v)
        for model in MODELS:
            signed = direction(actual, model)
            restored = direction(parts['total'], model)
            require(signed == before[model+'_sign'] and {signed, restored} != set(RESOLVED),
                    'changed decision')
            result[model+'_observed'] = signed
            result[model+'_restored'] = restored
            if i != j and rel == (0, 0):
                require(parts['relative'].direct == 0 and parts['odd'] == parts['mean'],
                        'nonzero relative effect')
                o, e = parts['odd'], parts['even']
                gap = abs(o.value)-abs(e.value)
                radius = getattr(o, model)+getattr(e, model)
                tables['common'].append(dict(**site, first=i, second=j, model=model, x=mean[0],
                    z=mean[1], odd=o.value, even=e.value, odd_cost=getattr(o, model),
                    even_cost=getattr(e, model), odd_sign=direction(o, model),
                    even_sign=direction(e, model), larger=stronger(o, e, model),
                    low_gap=down(gap-4*radius), high_gap=upper(gap+4*radius),
                    observed=signed, restored=restored))
        if i == 0:
            tables['assignments'].append(dict(**result, decision=before['decision']))
        if i != j:
            old = inputs['comparisons'][key]
            require(obs(old) == actual, 'different original comparison')
            tables['comparisons'].append(dict(**result, outcomes=old['outcomes'], band=old['band'],
                                              two_points=old['two_points'], resolved=old['resolved']))
    print('Rebuilt', *site.values(), flush=True)


def summary(tables):
    for m in MODELS:
        for group in ('relative', 'common', 'all'):
            rows_ = [r for r in tables['comparisons'] if group == 'all' or
                     (group == 'common') == (r['relative_x'] == r['relative_z'] == 0)]
            clear = Counter((r[m+'_observed'] in RESOLVED, r[m+'_restored'] in RESOLVED)
                            for r in rows_)
            yield dict(model=m, group=group, total=len(rows_), both=clear[True, True],
                       observed_only=clear[True, False], restored_only=clear[False, True],
                       neither=clear[False, False])


def run(folder: Path):
    folder.mkdir()
    verify_manifest('r391', 412)
    tables = defaultdict(list)
    tables['examples'] = list(examples())
    inputs = {k: index(rows(390, k), 'case width_mm '+('side ' if k == 'sections' else '')+
                       'first second') for k in ('sections', 'assignments', 'comparisons')}
    inputs['integrals'] = index(rows(383, 'integrals'), 'case width_mm side dx_um dz_um origin method')
    for row in rows(387, 'scales'):
        evaluate(dict(case=row['case'], width_mm=row['width_mm']), inputs, tables)
    tables['summary'] = list(summary(tables))
    expected = dict(examples=27, components=240, paths=160, vectors=480, assignments=250,
                    comparisons=3000, common=540, summary=9)
    require({k: len(v) for k, v in tables.items()} == expected, 'parity inventory')
    for name, records in tables.items():
        write_csv(folder/(name+'.csv'), records)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
