# Circulation around translated tracings

[Report and figure](../RING_LOOP.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_loop_check.py) · [Resource record](resources.txt)

## Sign conventions and controls

Keep the [R385 comparison](../r385/REPLAY.md) at release. The left ring
has a 2 mm core scale, 30° tilt and 3,600 mm²/s circulation. Keep a 9 mm
gap. Work in the laboratory x,z plane with x right and z up. The two
sections have opposite signs of normal vorticity in any one laboratory
convention. Take σ = +1 facing and −1 far. Set dl = (dx,dz) along
the local swirl, clockwise on the facing section and counterclockwise
on the far section. Then

    dn = σ(−dz,dx)       outward normal times length
    C = ∮ u · dl         local circulation
    C_clockwise = σ C    common clockwise convention.

The signed area in the x,z plot is negative facing and positive far.
Each [R351 section](../r351/budgets.csv) integrates to +0.0018 m²/s
locally at release for both the area integral and the velocity loop.
[Check both origins and representations](reference.csv). The clockwise
targets are +1,800 and −1,800 mm²/s. The local target T is +1,800 on
both. Each original curve was selected using the ideal field. Copies
retain its shape, area and direction of traversal.

## Why the first variation vanishes

Let Ω be the interior of the original smooth curve. Let ω be the
signed normal vorticity through the section, positive along its chosen
normal. With the velocity field fixed, Stokes' theorem and translation
give

    C(d) = ∫_Ω ω(p+d) dA.
    d/ds C(sv) at s = 0 = ∫_Ω v · ∇ω dA = ∮ ω v · dn.

Here v is any constant shift direction in the plane. The definition of
the [ideal boundary](../RING_CONTOUR.md) gives ω = c there. The last
integral is c times the flux of a constant vector through a closed
curve, hence zero. The boundary levels are about 142.915/s. In eight
checks the largest component of c ∮ dn is below 7.28 × 10⁻¹⁴ mm/s.
This tests normal closure with the recorded constant level. It does
not set the interpolated velocity's curl to that constant.

For a smooth boundary with nonzero normal derivative, the second
derivative is ∮ (∂ω/∂n)(v · n)² ds, since the tangential derivative
vanishes along the boundary. Here n is the outward unit normal.
Where the vorticity decreases outwards, this contribution is negative.
This explains the quadratic test below. Use actual finite changes in
the sampled field for every numerical decision. No derivative estimate
on the interpolant enters the verdicts.

## Two independent examples

On a unit circle centered at (−0.25,0.125) mm, use coordinates X,Z
relative to that center and add uniform drift (250,−125) mm/s. The
first test velocity is (Z,−X)(5−X²−Z²). Its clockwise vorticity is
10−4(X²+Z²), constant on the unshifted rim. A square mean of width
w replaces 5 by 5−w²/3. The full-square inverse adds h²/3 at pitch
h = 0.5 mm. For a shift (x,z) in mm the exact clockwise integral is

    C = π [8 − 2(w²−h²)/3 − 4(x²+z²)].

All four nonzero shifts give the same change −4π × 10⁻⁶ mm²/s.
For the second test, use the [R383 asymmetric polynomial](../r383/REPLAY.md#manufactured-translations)
with its velocity sign fixed at +1. The exact clockwise change is

    π (4x + 2z + 3x² + 6z²).

Reverse the path while retaining the same field to negate both results.
For w = 0, 0.1875, 0.46875 and 0.500 mm, use 128 angular radii and a
1,024-piece Cartesian circle spline. Include the seam, two or four grid
tangencies, square quadrature, independent forward and weight products,
matched translations, common arcs, divided weights, drift and integer
labels. In [160 controls](circles.csv) the maximum errors in the integral
and its change are below 1.922 × 10⁻¹⁰ and 6.782 × 10⁻¹⁴ mm²/s.

## Circulation on the sampled maps

Recover the [ten readings](../r375/direct_observations.csv), four point
repeats, four placements, 902 grid addresses, 2,266 velocity pairs,
60 source digests, the native widths and the fixed h-width correction.
Recheck all 960 [support records](../r383/support.csv) before integration.
No new physical samples enter. For all 500 R385 [outcomes](../r385/summary.csv)
including both budgets, reconstruct the response, K and E scaling, both
margins, uncertainty limits and signed tests. Require exact field matches.
A miss is a resolved error outside ±1% of the partner's initial slowing.

For each side and each original or displaced trace rotate the [stored
outward weights](../r383/weights.csv) W to tangential weights
L = σ(W_z,−W_x) at every address. Use exact fractions of the stored
numbers for both signed components. Verify the local loop and the
opposite laboratory signs against [R383](../r383/integrals.csv) and
the unshifted [R381 products](../r381/products.csv). Independently,
invert four square means per axis by polynomial differences and
integrate the interpolated velocities times the tangents on that
section's own grid and knot cuts. Use peak and geometric-line origins,
angular and Cartesian curves, the [frozen refinements](PLAN.md) and
both the original and translated frames.

For each displacement d, report the three differences

    original bias = C(0) − T
    change        = C(d) − C(0)
    target error  = C(d) − T.

A common translation of both outlines and the entire sampling lattice
changes no local coordinate, velocity or line element. The 400
[product checks](products.csv) include this control, uniform drift,
integer relabeling and the separate and common-arc differences. In
the common-arc check take the union of both sets of cuts, subtract
velocities at equal path parameters, then apply the common tangent.
The largest loop product discrepancy is below 8.459 × 10⁻¹³ mm²/s.
The [2,400 forward checks](forward.csv) agree with the earlier loops
to within 1.137 × 10⁻¹² mm²/s.

Rotate the [divided vector Q](../r383/REPLAY.md#checking-cancellation-before-integration)
by the same signed permutation, giving Q_L. For each nonzero shift
use t = ±1/500, including the sign. Check L(d)−L(0) = t Q_L by
coefficient and by signed product. The largest [1-distance and product
residual](divided.csv) are below 6.774 × 10⁻¹⁴ mm and 2.188 × 10⁻¹³
mm²/s. All identity changes are exactly zero in the decision arithmetic.

## Charges for tangential integrals

Rebuild [forward charges](changes.csv) separately for uₓ dx, u_z dz
and their sum. Keep the floor of 0.00002 mm²/s, the last absolute
source, radial, angular, level and Gauss changes, and the independent
spline, relabeling and drift discrepancies at each origin. Take the
larger subtotal, add the change of origin, discrepancy with the signed
product and full node allowance A. Take D to be the maximum of that
whole-loop cost, the sum of the two component costs and the original
[R381 forward and direct loop costs](../r381/uncertainty.csv).
The component calculation pays two floors and both node charges.

A signed permutation preserves all absolute coefficient sums and
1-distances. Thus the R383 radii on W and Q carry to L and Q_L.
Retain every contribution, including the unscaled divided floor,
the sum of both absolute radii as a minimum on the divided radius
and the largest divided discrepancy over all refinements. For absolute
sum M, weight radius R, maximum component speed U and [velocity
radius V](../r380/nodes.csv), recompute

    B(M,R) = RU + max(MV, 2A) + RV.

Take the largest of D, B for L and the original R381 total for the
absolute circulation radius at each position. Charge both endpoints
in full for a **separate** change. For a **paired** change use

    D(0) + D(d) + |t| B(‖Q_L‖₁,R_Q) + 2A + e_Q + e_forward.

Here e_Q is the divided product residual and e_forward is the larger
of the common-arc and separate forward change residuals against the
exact product difference. Round nonnegative costs outward. Only the
change at a fixed trace gets zero extra cost. [All budgets](uncertainty.csv)
give absolute radii below 0.004898 mm²/s. The nonzero displacements
give paired radii from 0.00009825 to 0.00010024 and separate radii
from 0.0090104 to 0.0097943 mm²/s, rounded outward.

For a center m with limits l,u check both 4l−3m > 0 and 5m−4u > 0.
Check both on (−m,−u,−l) for a negative sign. Leave ties and insufficient
separation unresolved. [Exact tests](conditions.csv) cover the target
error and both changes for every row of [loops.csv](loops.csv).
In [pairs.csv](pairs.csv) join each section by site, width and its own
displacement. The counts of fixed, unresolved and resolved changes
sum to two. [Summary](summary.csv) counts a pair once when either
change clears both tests. Every count refers to the same numerical
budget for the two changes and the estimate of slowing. Strict tests
on these numerical sensitivities are separate from physical uncertainties.

## Replay

From the repository root on the recorded stack run

    bash docs/physics-first/r386/replay.sh

Use WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON to override
the numerical interpreter, SciPy directory and plotting interpreter.
Use disk scratch, one numerical thread, 1,536 MiB address space and
420 s per command. Verify 4,454 earlier entries, 29 R374 interruption
hashes, 302 inputs and 24 result hashes before and after. Run 843
prerequisites. Rebuild the 13 direct tables and 93 generated files
from R379–R385. Compare the 11 R386 tables and figure byte for byte.
Run 878 targeted tests including [method tests](../../../tests/test_ring_loop.py)
and an [independent standard-library audit](../../../tests/test_ring_loop_archive.py).
Byte identity depends on the stack. Keep the [scope and stops](PLAN.md).
[Next task](../../../SESSION_HANDOFF.md#next-task)
