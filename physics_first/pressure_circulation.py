"""R310 interior circulation per area on R297 edges, with R309 face means.

All outputs omit one ring of cells. These are diagnostic operators only.
"""
import numpy as np

from .disk_circulation import Edges, curl


def _filter(a, along_x):
    """Replace the transverse segment mean by the tangential one through h²."""
    center = a[1:-1, 1:-1]
    x_sum = a[1:-1, :-2] + a[1:-1, 2:]
    y_sum = a[:-2, 1:-1] + a[2:, 1:-1]
    delta = x_sum - y_sum if along_x else y_sum - x_sum
    return center + delta/24


def reconstructed(e: Edges, h: float) -> np.ndarray:
    """B on transverse means, accurate through the cubic moments."""
    if (e.x.ndim != 2 or e.y.shape != (e.x.shape[0]-1, e.x.shape[1]+1)
            or min(e.y.shape[0], e.x.shape[1]) < 3 or not h > 0):
        raise ValueError('need matching edges, an interior square and positive spacing')
    return curl(Edges(_filter(e.x, True), _filter(e.y, False)), h)


def separated(total: Edges, pressure: Edges, h: float) -> np.ndarray:
    """Use the known discrete pressure acceleration from the same force evaluation."""
    if total.x.shape != pressure.x.shape or total.y.shape != pressure.y.shape:
        raise ValueError('pressure and total must use the same edges')
    remaining = Edges(total.x-pressure.x, total.y-pressure.y)
    return reconstructed(remaining, h) + curl(pressure, h)[1:-1, 1:-1]
