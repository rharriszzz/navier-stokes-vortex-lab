"""Independent R440 check. Only the standard library and the R439 decimal checker."""
import argparse
from bisect import bisect_left
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from .check_ring_square_flux import (
    DOCS, STUDY, Outline, binary, check, circle_constant, gauss, point, rational, rows, trig,
)

HERE = DOCS/'r440'
BASE = ('length', 'coarse', 'fine', 'wide', 'narrow')


def pair(row):
    return tuple(tuple(rational(row[prefix+j]) for j in 'xz') for prefix in ('', 'fine_'))


def distance(p, c, w):
    return ((p[0]-c[0])**2+(p[1]-c[1])**2+w*w/6).sqrt()


def crossing(shape, a, b, levels):
    if a['exit'] in ('x', 'z'):
        return shape.crossing(dict(a, exit_axis=a['exit'], exit_mm=a['level']), b)
    check(a['exit'] == 'switch' and pair(a) == pair(b), 'switch label')
    j = int(a['level'])
    check({int(a['active']), int(b['active'])} == {j, j+1}, 'branch transition')
    c, d = pair(a)
    h = levels[j]

    def f(theta):
        # Solve d0² − d1² − h² = 2 h d1, without differentiating d0.
        p, v = shape.path(theta)
        u = distance(p, d, D('.25'))
        lhs = sum((x-y)*(2*t-x-y) for t, x, y in zip(p, d, c))+D(1)/32
        du = sum((t-x)*z for t, x, z in zip(p, d, v))/u
        derivative = 2*sum((x-y)*z for x, y, z in zip(d, c, v))-2*h*du
        return lhs-h*h-2*h*u, derivative

    lo, hi = rational(a['stop']), rational(b['start'])
    check(F(b['start'])-F(a['stop']) == F(1, 2**37) and f(lo)[0]*f(hi)[0] < 0,
          'switch bracket')
    root = (lo+hi)/2
    for _ in range(4):
        value, slope = f(root)
        root -= value/slope
    check(lo < root < hi and abs(f(root)[0]) < D('1e-44'), 'switch root')
    return root


def integral(shape, l, r, row, levels, order, inspect):
    c, d = pair(row)
    tau = shape.tau
    result = [D(0)]*8
    for t, weight in gauss(order):
        p, v = shape.path((l+r+t*(r-l))/2)
        x, z = p
        dx, dz = v
        speed = (dx*dx+dz*dz).sqrt()
        u, f = distance(p, c, D('.5')), distance(p, d, D('.25'))
        if inspect:
            check(bisect_left(levels, u-f) == int(row['active']), 'active set')
            # The complete patches are rectangles. Every node must be inside both.
            for center, half in ((c, D('.25')), (d, D('.125'))):
                check(abs(x-center[0]) < half and abs(z-center[1]) < half, 'coverage')
        terms = [speed, u*speed, f*speed]
        tangential = []
        for k in (2*tau, 4*tau):
            a, b = (trig(k*(y-h), tau)[0]/k for y, h in zip(p, shape.peak))
            terms.append(shape.sign*(dx*b-dz*a))
            tangential.append(dx*a+dz*b)
        terms.extend(tangential)
        terms.append(shape.sign*(dx*(z-shape.center[1])-dz*(x-shape.center[0]))/2)
        for j, value in enumerate(terms):
            result[j] += value*weight
    return [q*(r-l)/2 for q in result]


def audit(folder, side, origin, parents, children, levels):
    tag = dict(side=side, origin=origin)
    peak = point(rows(STUDY, 'geometry', side=side, origin='peak', mode='0')[0])
    shape = Outline(rows(STUDY, 'geometry', **tag), side, peak, parents)
    arcs = rows(folder, 'arcs', **tag)
    check([int(r['index']) for r in arcs] == list(range(len(arcs))), 'arc index')
    check(rational(arcs[0]['start']) == 0 and arcs[-1]['exit'] == 'seam'
          and abs(rational(arcs[-1]['stop'])-shape.tau) < D('1e-35'), 'seam')
    roots = [D(0)]+[crossing(shape, a, b, levels) for a, b in zip(arcs, arcs[1:])]+[shape.tau]
    totals = {key: D(0) for key in BASE+('t1', 't2', 'area')}
    mixed = [D(0)]*len(levels)
    active = [D(0)]*len(levels)
    change = D(0)
    for i, row in enumerate(arcs):
        l, r = roots[i:i+2]
        check(l < r, 'root ordering')
        x, z = shape.path((l+r)/2)[0]
        for c, nodes in zip(pair(row), (parents, children)):
            closest = min(nodes, key=lambda y: (x-y[0])**2+(z-y[1])**2)
            check(c == closest, 'wrong cell')
        small = integral(shape, rational(row['start']), rational(row['stop']),
                         row, levels, 32, False)
        for key, v in zip(BASE, small):
            check(rational(row[key+'_low']) < v < rational(row[key+'_high']), 'trimmed '+key)
        p = integral(shape, l, r, row, levels, 20, False)
        q = integral(shape, l, r, row, levels, 32, True)
        for key, a, b in zip(totals, p, q, strict=True):
            change = max(change, abs(a-b))
            totals[key] += b
        for j, h in enumerate(levels):
            mixed[j] += min(q[1], q[2]+h*q[0])
            if q[2]+h*q[0] < q[1]:
                active[j] += q[0]
    check(change < D('1e-13'), '20 and 32 point rules')
    check(max(abs(totals[k]) for k in ('t1', 't2')) < D('1e-25'), 'wave circulation')
    for row in rows(STUDY, 'recovery', **tag):
        check(abs(totals['area']-binary(row['area_mm2'])) < D('1e-8'), 'rim area')
    data = {k: totals[k] for k in BASE}
    for j, (h, a) in enumerate(zip(mixed, active)):
        data[f'h{j}'], data[f'active{j}'] = h, a
    saved = rows(folder, 'enclosures', **tag)
    check([r['quantity'] for r in saved] == list(data), 'integral list')
    differences = {}
    for r in saved:
        key = r['quantity']
        value = data[key]
        check(rational(r['low']) <= value <= rational(r['high']), 'enclosure '+key)
        differences[key] = abs(binary(r['center'])-value)
    check(max(differences.values()) < D('1e-12'), 'central integrals')
    switches = sum(r['exit'] == 'switch' for r in arcs)
    print(side, origin, 'arcs', len(arcs), 'switches', switches,
          f'max_rule_change={change:.5g} max_central_change={max(differences.values()):.5g}',
          flush=True)
    return data, (len(arcs)-1-switches, switches, len(arcs), len(data))


def means(folder, parents, children):
    """Direct integration from each endpoint, using both peaks and both frequencies."""
    tau = 2*circle_constant()
    seen, groups = set(), {}
    peaks = {s: point(rows(STUDY, 'geometry', side=s, origin='peak', mode='0')[0])
             for s in ('facing', 'far')}
    for r in rows(folder, 'means'):
        side = r['side']
        parent = tuple(rational(r[j]) for j in 'xz')
        offsets = tuple(rational(r['d'+j]) for j in 'xz')
        c = tuple(u+v for u, v in zip(parent, offsets))
        check(c in children and c not in seen and parent in parents
              and all(abs(v) == D('.125') for v in offsets), 'child address')
        seen.add(c)
        check(sum((a-b)**2 for a, b in zip(c, peaks[side])) < 25, 'wrong patch')
        group = groups.setdefault(parent, [D(0)]*4)
        for i, (key, k) in enumerate([('wide', 2*tau), ('narrow', 4*tau)]):
            total = D(0)
            for m, j in enumerate('xz'):
                x = c[m]-peaks[side][m]
                a, b = (trig(k*(x+t), tau)[1] for t in (-D('.125'), D('.125')))
                value = (a-b)*4/(k*k)*(1 if side == 'facing' else -1)
                if not i:
                    check(rational(r[j+'_low']) <= value <= rational(r[j+'_high']), 'mean '+j)
                else:
                    check(abs(value) < D('1e-43'), 'full-period mean')
                check(abs(binary(r[key+'_'+j])-value) < D('1e-14'), 'mean quadrature')
                total += value**2
                group[2*i+m] += value
            if not i:
                check(rational(r['norm_low']) <= total.sqrt() <= rational(r['norm_high']),
                      'vector norm')
    check(seen == children and set(groups) == parents, 'incomplete view')
    check(max(abs(v) for g in groups.values() for v in g) < D('1e-43'), 'four means')


def verify(folder):
    with localcontext() as ctx:
        ctx.prec = 50
        parents = {point(r) for r in rows(DOCS/'r379', 'velocities', case='lower', width_mm='0.5')}
        children = {(x+a, z+b) for x, z in parents for a, b in
                    product((-D('.125'), D('.125')), repeat=2)}
        check(len(parents) == 220 and len(children) == 880, 'patch sizes')
        means(folder, parents, children)
        nodes = rows(folder, 'nodes')
        levels = [rational(r['t']) for r in nodes]
        counts = [0]*4
        for origin in ('peak', 'line'):
            total = {}
            for side in ('facing', 'far'):
                values, inventory = audit(folder, side, origin, parents, children, levels)
                for j, n in enumerate(inventory):
                    counts[j] += n
                for k, v in values.items():
                    total[k] = total.get(k, D(0))+v
            for i, row in enumerate(nodes):
                value, length = total[f'h{i}'], total[f'active{i}']
                check(rational(row['low']) <= value <= rational(row['tangent_high'])
                      <= rational(row['high']), 'tangent bound')
                check(rational(row['active_low']) <= length <= rational(row['active_high']),
                      'length bound')
            for row in rows(folder, 'cutoffs'):
                left = levels.index(rational(row['left']))
                right = levels.index(rational(row['right']))
                target = rational(row['target'])
                check(total[f'h{left}'] < target < total[f'h{right}'], 'contact side')
                # Secant below, tangent above, independently of the interval implementation.
                x, y = levels[left], levels[right]
                u, v = total[f'h{left}'], total[f'h{right}']
                rate = rational(row['slope'])*44/45
                a, b = (rational(row[k])/rate for k in ('eta_safe', 'eta_insufficient'))
                check(x < a < b < y and u+(a-x)*total[f'active{left}'] < target
                      < u+(b-x)*(v-u)/(y-x), 'contact bounds')
    print('Verified {} edges, {} switches, {} arcs, {} integrals and 880 pairs of means.'
          .format(*counts))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path, nargs='?', default=HERE)
    verify(parser.parse_args().folder)
