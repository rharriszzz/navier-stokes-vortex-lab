"""A second test of the full physical path difference for the saved histories.

Close each raw signed graph and project it onto the w vertices. Restore
the physical radius and readings separately. There is no need to reuse
the original correction of the projected witness. Only these restored
inequalities involve u after fixing w.

For the archived same-scale cases, check that every sum of two distinct
positions follows from their individual bounds, including strictness.
Then w=z−u turns every remaining constraint into another signed graph.
This shortcut is checked on every use. It is not a general assumption
about arbitrary endpoint intervals.
"""
from functools import lru_cache
from itertools import combinations

from tests.ring_lag_reference_oracle import ZERO, admitted, closure, graph, prepare


def _parts(h, k, r, c, e, mode, edges, origin):
    model = prepare(h, k, r, c, e, mode, edges, origin)
    common = tuple((s, 0, 2*r, False) for s in (-1, 1))
    for i, a in enumerate(c, 2):
        for s in (-1, 1):
            common += ((i*s, 0, r+s*origin, False),)
            if a is not None:
                common += ((i*s, -s, e+s*a, False),)

    # Vertex 1 is u. Vertices 2 through n+1 are the physical positions.
    def index(i):
        return i-2 if i > 0 else i+2

    for part in model.parts:
        rows = list(common)
        ends = tuple(s*z for z in part.zeros[:len(h)] for s in (-1, 1))
        lower = {i: part.need(i, i, 2) for i in ends}
        for i, (a, strict) in lower.items():
            v = (1 if i > 0 else -1) if mode == 'scale' else 0
            rows.append((-index(i), v, -a, strict))
        for i, j in combinations(ends, 2):
            if i == -j:
                continue
            a, s = lower[i]
            b, t = lower[j]
            bound, strict = part.need(i, j)
            if (a+b, s or t) >= (bound, strict):
                continue
            assert mode == 'fixed' or i*j < 0, 'a nonredundant sum requires a different proof'
            rows.append((-index(i), -index(j), -bound, strict))
        yield tuple(rows)


def _implied(need, i, j, c, s):
    if need(-i, -j) >= (-c, s):
        return True
    a, x = need(-i, -i, 2)
    b, y = need(-j, -j, 2)
    return (a+b, x or y) >= (-c, s)


def _leftovers(region, alternatives):
    need = closure(region)
    if not need:
        return
    cuts = []
    for other in alternatives:
        missing = tuple(row for row in other if not _implied(need, *row))
        if not missing:
            return
        if closure(region+missing):
            cuts.append(missing)
    if cuts:
        cuts.sort(key=len)
        for i, j, c, s in cuts[0]:
            yield from _leftovers((*region, (-i, -j, -c, not s)), cuts[1:])
    else:
        lo, left = need(1, 1, 2)
        hi, right = need(-1, -1, 2)
        yield lo, -hi, not left, not right


@lru_cache(maxsize=1024)
def exclusive(h, k, r, c, e, mode, edges=graph.SQUARE, origin=ZERO):
    other = 'scale' if mode == 'fixed' else 'fixed'
    now = _parts(h, k, r, c, e, mode, edges, origin)
    remove = tuple(_parts(h, k, r, c, e, other, edges, origin))
    return graph.merged(t for q in now for t in _leftovers(q, remove))


def first(spans):
    if not spans:
        return graph.NEVER
    start = min(max((a, not l), (-b, not r)) for a, b, l, r in spans)
    assert not admitted(start, ZERO)
    return start
