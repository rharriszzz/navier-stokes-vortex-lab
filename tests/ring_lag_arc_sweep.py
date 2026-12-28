"""R426. Lift every contact and open piece, expanding the arc last at fixed A,B,X."""
from bisect import bisect_left, bisect_right
from fractions import Fraction as F
from functools import cache
from itertools import pairwise

from tests.ring_lag_arc_cycles import grid, projection, reports, scaled, track


def answers(a, b, ell, eta):
    """Check a report in µm against the independent directed cycle assignments."""
    scale, u, v, x, r = scaled(a, b, ell, eta)
    h = 2*scale
    if not (-h <= u <= v <= h and -h <= x < h and 0 <= r <= h):
        raise ValueError('invalid report')
    cuts, codes = track(scale, u, v)
    exact, spans = grid(codes)
    point = exact[bisect_left(cuts, x)+bisect_right(cuts, x)-1]
    if not r:
        return point, point, point
    i, j = bisect_right(cuts, x-r)-1, bisect_left(cuts, x+r)-1
    return (point, *spans[i][j])


def centers(scale, a, b):
    """Return every X stratum in [−2,2), in units of 1/(4*scale)."""
    ordered = {2*(c*scale+i*a+j*b) for c, i, j in projection()[2]}
    points = sorted(t for t in ordered if -8*scale <= t <= 8*scale)
    for u, v in pairwise(points):
        yield u
        yield (u+v)//2


def radii(cuts, x, half):
    """Each nonempty piece (r1,r2] gives the decisions at r2. Test η = 0 separately."""
    return sorted({d for t in cuts if 0 < (d := abs(t-x)) < half} | {half})


@cache
def outcomes():
    """One representative for each ordered triple of 28-bit decision masks."""
    profiles = {}
    center_count = count = 0
    tracks = set()
    for scale, a, b in reports():
        cuts, codes = track(4*scale, 4*a, 4*b)
        tracks.add(codes)
        exact, spans = grid(codes)
        for x in centers(scale, a, b):
            center_count += 1
            point = exact[bisect_left(cuts, x)+bisect_right(cuts, x)-1]
            profiles.setdefault((point, point, point), (scale, a, b, x, 0))
            steps = radii(cuts, x, 8*scale)
            count += len(steps)+1
            for r in steps:
                u, v = spans[bisect_right(cuts, x-r)-1][bisect_left(cuts, x+r)-1]
                profiles.setdefault((point, u, v), (scale, a, b, x, r))
    return profiles, len(tracks), center_count, count


def cases():
    for m, a, b, x, r in outcomes()[0].values():
        yield F(a, 5*m), F(b, 5*m), F(x, 20*m), F(r, 20*m)


def text():
    return 'a\tb\tell\teta\n' + ''.join('\t'.join(map(str, p))+'\n' for p in cases())


def changes(a, b, ell):
    """Only the distinct radius pieces. First isolate zero, then use (lo,hi]."""
    scale, u, v, x = scaled(a, b, ell)
    cuts, codes = track(scale, u, v)
    exact, spans = grid(codes)
    point = exact[bisect_left(cuts, x)+bisect_right(cuts, x)-1]
    result = [(F(0), F(0), (point, point, point))]
    for r in radii(cuts, x, 2*scale):
        common, separate = spans[bisect_right(cuts, x-r)-1][bisect_left(cuts, x+r)-1]
        bits = (point, common, separate)
        lo, hi, last = result[-1]
        radius = F(r, 5*scale)
        if point & ~common or common & ~separate or last[1] & ~common or last[2] & ~separate:
            raise ValueError('lost an earlier match')
        if hi and bits == last:
            result[-1] = lo, radius, bits
        else:
            result.append((hi, radius, bits))
    return result
