"""R412. Which true vertical distances can a maximum step count mean?

Keep the interpretation of one record separate from comparing two
records marked on a single grid. No movement direction or group label
is needed to interpret the count.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache

from .ring_components import Axis, choices
from .ring_vertical import FINE, region_index, route

REFERENCES = ('none', 'lower', 'upper', 'equal', 'span')
REPORTS = ('three', 'certain', 'possible')
PROBLEMS = ('pairs', 'original')
OFFSETS = ('A', 'B', 'C')
SAMPLES = {'fine': (F(1, 2), F(0)), 'A': (F(4, 5), F(0)),
           'B': (F(4, 5), F(1, 2)), 'C': (F(4, 5), F(3, 10)),
           'unit': (F(1), F(0))}


def cell(d: F, axis: Axis) -> str:
    region_index(d)
    if not axis.span or not axis.span.contains(d):
        raise ValueError('unavailable mark pattern')
    if d <= FINE:
        return 'fine'
    if d == 1:
        return 'unit'
    return {(1, 1): 'A', (1, 2): 'B', (2, 1): 'C'}[axis.negative, axis.positive]


def reference(axis: Axis, name: str) -> int | None:
    if name not in REFERENCES:
        raise ValueError('unknown reference')
    a, b = axis.negative, axis.positive
    return {'none': None, 'lower': a, 'upper': b, 'equal': int(a == b), 'span': a+b}[name]


def maximum(i: int, j: int, axis: Axis) -> int:
    """Largest saved vertical change in steps on either side."""
    lengths = (0, axis.negative, axis.positive, axis.negative+axis.positive)
    return max(lengths[r] for r in route(i, j))


@dataclass(frozen=True)
class Meaning:
    """All grids compatible with this count and reference, in phase order."""
    options: tuple[tuple[Axis, int], ...]

    @property
    def distances(self) -> tuple[int, ...]:
        return tuple(sorted({length for _, length in self.options}))

    def answer(self, report: str = 'three') -> str:
        if report not in REPORTS:
            raise ValueError('unknown report')
        yes = {length == 2 for _, length in self.options}
        if report == 'three' and len(yes) == 2:
            return 'uncertain'
        return 'yes' if (any(yes) if report == 'possible' else all(yes)) else 'no'


@lru_cache(maxsize=4096, typed=True)
def interpret(d: F, steps: int, problem: str = 'pairs', ref: str = 'none',
              value: int | None = None) -> Meaning:
    """Consider every phase consistent with a single indicated measurement.

    At a fixed phase, the three distinct positions are strictly ordered.
    A maximum can equal zero, either adjacent gap, or the whole span.
    A movement from the original at center can never cover the whole span.
    """
    region_index(d)
    if problem not in PROBLEMS or type(steps) is not int or steps < 0:
        raise ValueError('expected a problem and a nonnegative integer count')
    if ref not in REFERENCES or (ref == 'none' and value is not None) or (
            ref != 'none' and type(value) is not int):
        raise ValueError('missing or invalid reference')
    support = []
    for axis in choices(d):
        if reference(axis, ref) != value:
            continue
        a, b = axis.negative, axis.positive
        levels = {0: 0, a: 1, b: 1}
        if problem == 'pairs':
            levels[a+b] = 2
        if steps in levels:
            support.append((axis, levels[steps]))
    if not support:
        raise ValueError('count and reference cannot occur on this grid')
    return Meaning(tuple(support))


def read(d: F, axis: Axis, i: int, j: int, problem: str, ref: str) -> Meaning:
    """Observe a movement. Its actual phase is used only to obtain the inputs."""
    cell(d, axis)
    if problem == 'original' and i != 0:
        raise ValueError('expected an original at center')
    return interpret(d, maximum(i, j, axis), problem, ref, reference(axis, ref))
