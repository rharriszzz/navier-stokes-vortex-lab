"""R317. Construct exact shared momentum and kinetic fluxes for R315.

Use integer (x, y) coordinates in h/2. Even-even sites are cells, odd-odd
sites are corners, and odd-even and even-odd sites carry u and v. Strip
rho from fluxes and rho/h from rates. Positive flux goes right or up.
"""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]/'docs/physics-first'
INPUTS = {
    'r315/witness.json': '8277198745a6df0a5240a18932acfeed14ccdb4ba897f3dbb43ce17e705be3a3',
    'r316/controls.json': 'ea11f9b303dc79e6d26d997ab5db787dc031eb28c5870ed5e0dac0dcaadf5860',
    'r316/errors.npz': 'b17e4e31b1680d0d37bf190c1e6003cc9736f09cef2f515ab2d815a88165ad13',
    'r317/PLAN.md': '3661292e4517e39d6563e325d9818b3195a8069c58bfa700a6aa0c7bdd0b45de',
}


def inputs(root: Path = ROOT) -> list:
    for name, digest in INPUTS.items():
        if sha256((root/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed prerequisite {name}')
    return json.loads((root/'r315/witness.json').read_text())['products']


def relative(sites, origin):
    return tuple(sorted((x-origin[0], y-origin[1]) for x, y in sites))


def loads(products, kinetic=False):
    """Collect deposits for each fixed pair or triple, up to whole-cell shifts."""
    groups = defaultdict(lambda: defaultdict(F))
    for a, b, value in products:
        for i in range(2):
            face = (1-i, i)
            pair = [(face[0]+r[i], face[1]+r[1-i]) for r in (a, b)]
            sites = [*pair, face] if kinetic else pair
            origin = tuple(2*(min(axis)//2) for axis in zip(*sites))
            group = groups[relative(sites, origin)]
            x, y = face[0]-origin[0], face[1]-origin[1]
            if kinetic:
                for s in (-1, 1):
                    group[x+s*(1-i), y+s*i] += F(value)/2
            else:
                group[x, y] += F(value)
    return groups


def primitive(row):
    """Return cut values for a finite line of loads. Left exterior flux is zero."""
    result = {}
    flux = F(0)
    if row:
        for k in range(min(row), max(row)+1, 2):
            flux -= row.get(k, 0)
            if flux:
                result[k+1] = flux
    if flux:
        raise ValueError('unbalanced line')
    return result


def midpoint_weights(a, b):
    """Nearest odd coordinate to (a+b)/2, splitting ties exactly."""
    k, rem = divmod(a+b, 4)
    return {2*k+1: F(1)} if rem else {2*k-1: F(1, 2), 2*k+1: F(1, 2)}


def momentum(pair, load):
    """One symmetric momentum flux tensor per pair. Yield (name, cut, flux)."""
    rows, columns = defaultdict(F), defaultdict(F)
    for (x, y), c in load.items():
        if x % 2:
            rows[y] += c
        else:
            columns[x] += c
    horizontal = primitive(rows)
    vertical = primitive(columns)
    total = sum(horizontal.values())
    if total != sum(vertical.values()):
        raise ValueError('unbalanced moment')

    wx, wy = (midpoint_weights(a, b) for a, b in zip(*pair))
    residual = defaultdict(F, load)
    xs = sorted(vertical.keys() | wx.keys())
    ys = sorted(horizontal.keys() | wy.keys())
    for x, y in product(xs, ys):
        a, b = wx.get(x, 0), wy.get(y, 0)
        cross = a*horizontal.get(y, 0) + b*vertical.get(x, 0) - a*b*total
        if cross:
            yield 'xy', (x, y), cross
            # Subtract the deposits from this corner in both components.
            residual[x, y-1] += cross
            residual[x, y+1] -= cross
            residual[x-1, y] += cross
            residual[x+1, y] -= cross

    lines = defaultdict(dict)
    for (x, y), c in residual.items():
        if x % 2:
            lines['xx', y][x] = c
        else:
            lines['yy', x][y] = c
    for (name, fixed), line in lines.items():
        for k, flux in primitive(line).items():
            yield name, ((k, fixed) if name == 'xx' else (fixed, k)), flux


def kinetic(load):
    """Balance the work of one triple via signed transfers between cells."""
    if sum(load.values()):
        raise ValueError('unbalanced work')
    active = [p for p in load if load[p]]
    for start, end in combinations(active, 2):
        # Summing signed receipts over every partner gives load[end].
        half = (load[end]-load[start])/(2*len(active))
        for order in ((0, 1), (1, 0)):
            p = list(start)
            for axis in order:
                sign = 1 if end[axis] > p[axis] else -1
                while p[axis] != end[axis]:
                    p[axis] += sign
                    yield ('kx', 'ky')[axis], tuple(p), sign*half
                    p[axis] += sign


def construct(products):
    """Store each polynomial once, with input offsets relative to its cut."""
    cuts = {k: defaultdict(F) for k in ('xx', 'xy', 'yy', 'kx', 'ky')}
    for pair, load in loads(products).items():
        for name, center, flux in momentum(pair, load):
            cuts[name][relative(pair, center)] += flux
    for triple, load in loads(products, kinetic=True).items():
        for name, center, flux in kinetic(load):
            cuts[name][relative(triple, center)] += flux
    return {name: [[*key, str(c)] for key, c in sorted(row.items()) if c]
            for name, row in cuts.items()}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    data = construct(inputs())
    with args.output.open('x') as f:
        # One row per product.
        blocks = [f'  "{name}": [\n    ' + ',\n    '.join(map(json.dumps, rows)) + '\n  ]'
                  for name, rows in data.items()]
        f.write('{\n' + ',\n'.join(blocks) + '\n}\n')
