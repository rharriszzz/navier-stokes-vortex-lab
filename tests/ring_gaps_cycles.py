"""Independent R422 proof by cycle sums on absolute mark assignments.

Use the earlier graph of 0, −s, facing phase and far phase. Enumerate
the two reference cell pairs independently, with no production helper.
Apply the requested information only after feasibility is established.
"""
from collections import defaultdict
from functools import cache
from itertools import product

from tests import ring_signs_cycles as graph
from tests.test_ring_alignment_archive import LABELS
from tests.test_ring_hidden_archive import geometry
from tests.test_ring_lag_archive import candidate, inventory

MODES = ('none', 'lower', 'upper', 'equal', 'both')
SIGNS = {'negative': -1, 'zero': 0, 'positive': 1}
TARGETS = tuple(product(LABELS, repeat=2))
OPTIONS = tuple(product(MODES, MODES, (*SIGNS, 'reported')))


def answer(gaps, mode):
    lower, upper = gaps
    return {'none': None, 'lower': lower, 'upper': upper, 'equal': lower == upper,
            'both': gaps}[mode]


@cache
def shared(a, b):
    return tuple(k for k in MODES if answer(LABELS[a], k) == answer(LABELS[b], k))


@cache
def sources():
    """Enumerate every reference jump on four axes. Check both drawing orders."""
    found = []
    for number, z in inventory():
        a, b = candidate(number, z)
        for jumps in product((-1, 0, 1), repeat=4):
            def same(i):
                left, right = (u-v for u, v in zip(a[i], b[i], strict=True))
                return (left, right) == (jumps[2]-jumps[0], jumps[3]-jumps[1])
            if same(1) != same(2):
                raise ValueError('start and end differ on reversal')
            if same(1):
                found.append((number, (z[:2], jumps[:2]), (z[2:], jumps[2:])))
    return tuple(found)


@cache
def local():
    """Check that the independent sweep includes all planes for these new assignments."""
    branches = {(*side, t) for _, a, b in sources() for side in (a, b) for t in TARGETS}
    forms = set()
    for branch, wrap, sign in product(branches, (-1, 0, 1), SIGNS.values()):
        forms.update(graph.inequalities(*branch, wrap, sign, None) or ())
    if forms != set(graph.forms()):
        raise ValueError('new cycle planes need their own projection')
    return {(b, s): graph.local_region(b, s, None) for b in branches for s in SIGNS.values()}


@cache
def feasible():
    """For each joint assignment intersect the two exact feasible regions."""
    regions = local()
    found = []
    for n, a, b in sources():
        for t, u, (name, sign) in product(TARGETS, TARGETS, SIGNS.items()):
            mask = regions[(*a, t), sign] & regions[(*b, u), sign]
            if mask:
                found.append((n, name, t, u, mask))
    return tuple(found)


@cache
def regions():
    union = defaultdict(int)
    for n, name, a, b, mask in feasible():
        for f, back in product(shared(a[0], b[0]), shared(a[1], b[1])):
            union[n, f, back, name] |= mask
            union[n, f, back, 'reported'] |= mask
    return {(n, *options): union[n, *options] for n, options in product(geometry(), OPTIONS)}


def flags(x, y, z):
    """Use h as the unit of length, so δ = 2 and w = x in these units."""
    if not 0 < x < 1 or not y or not z:
        return 'off'
    tests = dict(R=y > x, L=z > x, U=y > 2*x, V=z > 2*x,
                 T=y+z > 2-x, P=y > 2-2*x, Q=2 > 3*x)
    return ''.join(k for k, yes in tests.items() if yes) or 'base'


def label(d, r, v):
    return flags(2/d-2, 2*r/d, 2*v/d)


@cache
def expected():
    """Every feasible point, including all contacts, belongs to one swept truth set."""
    index = {}
    points, _ = graph.supports()
    tests = regions()
    for i, xyz in enumerate(points):
        code = flags(*xyz)
        for options in OPTIONS:
            selected = tuple(g for g in sorted(geometry()) if tests[g, *options] & (1 << i))
            if index.setdefault((*options, code), selected) != selected:
                raise ValueError('profile misses a transition', options, code)
    return index


@cache
def rule_mask(rule):
    points, _ = graph.supports()
    selected = 0
    for i, point in enumerate(points):
        code = flags(*point)
        if code != 'off' and (rule == 'always' or any(set(t) <= set(code) for t in rule.split('|'))):
            selected |= 1 << i
    return selected
