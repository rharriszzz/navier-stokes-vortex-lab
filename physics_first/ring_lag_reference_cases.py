"""R438. R437's entire comparison set, then four separate radius controls (µm)."""
from fractions import Fraction as F

from .ring_lag_bias_cases import scenarios as previous


CONTROLS = {
    'B-radius': ('B-shared', F('.010'), F('.015')),
    'four-radius': ('four-counts', F('.010'), F('.015')),
    'A-radius-missing': ('A-middle-missing', F('.020'), F(0)),
    'B-radius-missing': ('B-middle-missing', F('.020'), F(0)),
}


def scenarios():
    """Name, source, observations, κ, ρ, indications, ε₀, target."""
    originals = {}
    for item in previous():
        originals[item[0]] = item
        yield item
    for name, (source, radius, epsilon) in CONTROLS.items():
        _, _, pairs, k, _, c, _, target = originals[source]
        yield name, source, pairs, k, radius, c, epsilon, target
