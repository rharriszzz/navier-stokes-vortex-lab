# Displacing both outlines on the same velocity map

[Report and figure](../RING_OUTLINE.md) · [Frozen plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_outline_check.py) · [Checks and timings](resources.txt)

## What stays fixed

Use the [9 mm release](../r375/REPLAY.md#keep-the-physical-reference-fixed)
with 2 mm core scale, 3,600 mm²/s circulation per ring and 30° tilt
per ring. In the laboratory plane, +x is right and +z is up. Copy the
two outlines enclosing half the original circulation of the left ring
at release. The copies need not enclose that amount on the original
map. We make no adjustment to restore their circulation.

Recover the [ten direct observations](../r375/direct_observations.csv).
The four [point measurements](../r376/direct_observations.csv) repeat
four of the ten. The [replay](replay.sh) rebuilds all 13 direct tables
and compares 54 files from [R379](../r379/REPLAY.md), [R380](../r380/REPLAY.md),
[R381](../r381/REPLAY.md) and [R382](../r382/REPLAY.md) byte for byte.
Retain the same four native phases, 902 weight addresses, 2,266 velocity
pairs, 60 source digests, sampling widths and full-square inverse at
pitch h = 0.500 mm. These are point readings or square averages with
no added noise, velocity bias, gain, rotation or shear.

Apply a common displacement d to both outlines. Use only zero and
±0.001 mm along either axis separately. On a curve p with tangent
element dl = (dx,dz), the outward element is dn = σ(−dz,dx).
The facing section has σ = +1 and runs clockwise. The far section has
σ = −1 and runs counterclockwise. Translation changes neither element.

## Moving the entire measurement

Translate the sampling windows and nodes with the curves. At any
point the coordinate relative to the lower cell corner a obeys

    [(p+d) − (a+d)]/h = (p−a)/h.

The same sixteen addresses, corrected coefficients and velocity data
give the same velocity at each point. Both integrands u·dn and u·dl
are unchanged. This holds for arbitrary common readings, including any
uncertainty shared by the two copies. Thus the net outward flow and
circulation of each section, their differences and the original charged
estimate keep their values exactly. There is no subtraction of numerical
allowances. This is a change of coordinates. [Moving a grid through the
water](../RING_PHASE.md) would change the readings.

The [window checks](windows.csv) translate every node, point or square,
and assumed full-square footprint. Check the same integer addresses
after shifting the phase labels by (3,−2) cells. The largest position
and area residuals are below 3.553 × 10⁻¹⁵ mm and 1.777 × 10⁻¹⁵ mm².
At common curve parameters we also check the cell indices and local
coordinates. The largest [coordinate and weight differences](shared_weights.csv)
are below 7.106 × 10⁻¹⁵ cells and 1.550 × 10⁻¹³ mm. Numerical changes
in [net flow and circulation](integrals.csv) stay below 2.052 × 10⁻¹³
and 6.822 × 10⁻¹³ mm²/s. The largest [error change](projections.csv)
is below 2.634 × 10⁻¹² percentage points.

## Moving only the outlines

For each section keep the velocity array fixed. Evaluate its interpolant
at p+d. A fixed grid line at ordinate a now cuts the original curve at
ordinate a−d on that axis. The [geometry checks](../../../physics_first/ring_outline_geometry.py)
use both peak and geometric-line origins. For the convex trigonometric
curve obtain both turns of each coordinate from its derivative. For
the 512-piece Cartesian spline find every polynomial derivative root.
Require two distinct turns on each axis. At the extrema check positive
clearance from the limits of the complete cubic stencil. Check every
crossed line twice and every tangent line once. Retain simultaneous
x and z contacts and merge coincident integration cuts, including
knots and the periodic seam. Reject ambiguous near-tangencies.

Before integrating, require the outward element to have positive dot
product with position relative to the translated center. Check the
cell of each subarc against its quadrature points and the whole curve
against the original nodes. Across [960 support records](support.csv)
the least stencil clearance exceeds 0.012649 mm. No physical case has
a tangency. The largest trigonometric versus spline cut difference is
below 2.474 × 10⁻¹⁰ radians. Every native stencil fits. No extra
velocities enter the comparison.

For each curve form the [signed weights](weights.csv) W by integrating
the tensor product of the corrected cubic basis against dn. Use the
[R379 angular and Cartesian methods](../r379/REPLAY.md#from-an-outline-integral-to-weights)
on their own cuts. Check the [constant and affine moments](moments.csv).
The direct route interpolates velocities first and integrates both
dot products without W. Changes in the sign of the integrand need no
extra cuts for a signed net. At zero compare all settings against
the R375 integrals, which also split at flow reversals, and check all
80 fine section products against R382. Preserve the original intervals.

For all five offsets, [2,400 forward measurements](forward.csv) agree
with the weight products within 2.310 × 10⁻¹³ mm²/s. With the two origins
and two representations, [400 section comparisons](integrals.csv)
include circulation, relabeling and drift (250,−125) mm/s in both
frames. Their largest drift or label change is below 1.137 × 10⁻¹²
mm²/s. Use the same integer address for a physical node and subtract
far weights from facing weights before applying the velocities.
[All 200 contrasts](projections.csv) agree with direct integration
within 2.750 × 10⁻¹³ mm²/s.

## Checking cancellation before integration

The same nodes and curve parameter occur twice. Compute the change
three ways.

1. Subtract the two separately integrated endpoint weights at each
   address. Apply them to the saved readings as exact fractions of
   their binary64 values. Compare with subtracting the direct integrals.
2. On the union of both sets of cuts, subtract the two interpolated
   velocities first, then integrate their difference against the
   common dn. The largest discrepancy in the facing minus far change
   is below 2.498 × 10⁻¹³ mm²/s.
3. Independently integrate the [divided difference of the basis](../../../physics_first/ring_outline_difference.py).
   For a nonzero shift write t = d_axis/h = ±1/500. In the moving
   coordinate let L(y) = a y³ + b y² + c y + e on a unit cell.
   The corrected basis C = L − L″/24 obeys

       [C(v)−C(u)]/(v−u) = a(v²+uv+u²−1/4) + b(v+u) + c.

   At a grid line the two stencils have the same three nonzero
   coefficients (−1,26,−1)/24 on the same addresses. For a crossing,
   take the two polynomial slopes weighted by the fractions of the
   step on their respective cells. The transverse factor is unchanged.
   Scatter against the oriented element on the common split arcs to
   form Q in mm per cell of displacement. Then

       W(d) − W(0) = t Q,       ΔN = t Σ Qᵢ · uᵢ.

   This exact finite difference uses no Taylor truncation or added
   sampling positions. The alternate spline calculation projects both
   endpoints independently on cell moments and divides their difference
   by t. The [832 identities](identities.csv) compare the divided basis
   with two projections at identical quadrature nodes, and also compare
   the physical weight change on separate native partitions. The
   respective largest discrepancies are below 4.279 × 10⁻¹¹ mm per cell
   and 3.563 × 10⁻⁹ mm. The largest fine peak difference in the signed
   section change from applying t Q is below 6.368 × 10⁻¹⁴ mm²/s.

A development check compared Q with a four-point rule using *different*
integration cuts for each endpoint. At the lower placement on the
facing curve, for a left shift, the difference was 5.892 × 10⁻¹⁰ mm
before division. Division by 1/500 magnified it to 2.946 × 10⁻⁷ mm
per cell. Matching the quadrature nodes reduces the discrepancy to
6.107 × 10⁻¹² mm per cell or less. Keep the original 10⁻⁸ check on
the polynomial identity and on the physical difference. Also retain
the entire discrepancy on separate partitions, including the coarse
four-point value, in the uncertainty on Q. [Diagnostic](resources.txt)

## Manufactured translations

Use a circle of radius 1 mm centered at (−0.25,0.125) mm. At zero
it is tangent to four grid lines, including a contact at the seam.
Moving just the circle keeps two tangencies. On local coordinates X,Z
relative to the original center use

    uₓ =  250 + 3X + X² + X³ + σ(5Z + Z² + 2Z³)
    u_z = −125 + 2Z − 2Z² + Z³ − σ(6X + 2X² + X³).

For width w a square mean adds w²/12 to each square and multiplies
the linear correction to a cube by w²/4. Check the analytic samples
against three-point quadrature per direction on the translated windows.
The correction removes the h-width terms. For relative shift (x,z)
and q = 1/4 + (w²−h²)/12, the disk means of divergence and oriented
curl give the following flux and circulation.

    N = π [5 + 2x − 4z + 3(x²+z²+2q)]
    C = π [11 + 2z + 4x + 6z² + 3x² + 9q]

Use both orientations, a 128-radius angular circle and a 1,024-piece
spline, all four widths, both frames and all five offsets. Across
[160 controls](circles.csv) the largest errors in N, C and ΔN stay
below 9.946 × 10⁻¹¹, 1.918 × 10⁻¹⁰ and 5.854 × 10⁻¹⁴ mm²/s.
[Method tests](../../../tests/test_ring_outline.py) also check an
ellipse, affine fields, exact ties, the seam, missing support and
ambiguous contacts.

## Two ways to charge the change

The [summary](summary.csv) has three rows per observation and offset.
**Paired** measures the change on the common data. **Separate** uses
the same central change but charges separately computed endpoints.
**Shared** translates the entire measurement. The first two differ
only in numerical sensitivity. Zero and shared translation keep the
original limits exactly.

Use 128/256/512 sources, radial order 8/12/16, angular count 32/64/128,
level digits 5/9/14 and Gauss order 4/8/12. The point and square
checks include the original 4/6/8 averaging rules. For each origin
take the last absolute changes, independent projection, drift and
integer relabeling. Add a floor of 0.00002 mm for each vector or
0.00002 mm²/s for each measured net flow. Take the larger subtotal
and add the origin difference. For each vector use the sum of absolute
coefficient changes across all addresses and both components, retaining
any sign reversals. [Refinements](refinements.csv) · [Weight budgets](weight_costs.csv)

For the [forward cost](changes.csv) include the discrepancy with the
peak product and the full R375 node allowance A. Keep at least the
original R375 section sensitivity. Denote these costs at the two
endpoints by D₀ and D₁. For a vector of absolute sum W and numerical
radius R, maximum component speed U and [velocity radius](../r380/nodes.csv)
V, use the [R380 product cost](../r380/REPLAY.md)

    B(W,R) = R U + max(W V, 2 A) + R V.

Round all positive costs upward, including the three contributions.
Keep the node quadrature, primitive and projected comparisons, remainder,
reindexing and last source change in V.

- **Separate.** For each endpoint keep the largest of its forward
  cost, B on its absolute weights, and the [earlier R380 total](../r380/uncertainty.csv).
  Add both endpoints on each section. This allows unrelated weight
  errors before and after translation. It leaves all 40 nonzero cases
  unresolved. Added sensitivity ranges from 0.24208 to 0.24360 points.
- **Paired.** Form Q directly on a common curve. Compute its own full
  weight cost, including the 0.00002 mm floor. Take at least the sum
  of the full radii at the two endpoints. Add the largest error of
  either divided comparison over both origins and all settings.
  This gives R_Q below 0.000041791 mm per cell. The product cost of
  the change is |t| B(‖Q‖₁,R_Q) because the measured functional is t Q.
  Add D₀ + D₁ without scaling, a further 2 A, the discrepancy between
  t Q and the endpoint products and the discrepancy with the direct
  common-arc difference. The resulting [section cost](uncertainty.csv)
  stays below 0.000059841 mm²/s. No floor or error bar is subtracted.
  This calculation relies on translating a *copy* of each curve over
  identical readings. Two independently estimated curves need their
  own error model.

Let F,B denote facing and far fluxes, and T the sum of their change
costs. With the original [intervals](../r375/endpoint.csv) for K, E
and S = 100 K/E, use the exact central ratio of their stored K and E.
The signed error in percent and its change in percentage points are

    P = S(F−B) − 100,       ΔP = S(ΔF−ΔB).

The central K is 1.069494664134831. The signed E is −8.281259801078473
mm²/s. Check all K,E corners. The [added sensitivity](response.csv)
on ΔP is the sum of the following outward costs.

    max |S| T + max |S′−S| (|ΔF|+|ΔB|) + |ΔP − S ΔN_direct|

The maxima use the scale interval, with S′ a possible scale and S
in the difference its center. The last term uses the direct common-arc
change in facing minus far. Apply the same rule with K in place of S
for the signed estimate in mm²/s. The reported positive slowing is
the negative of this signed estimate. Keep the original charged limits
and add the signed change with its sensitivity. The added paired
sensitivity is below 0.001551 points in all 40 nonzero cases. The
smaller central shifts exceed 0.02029 points in magnitude. Their
directions are resolved even where the 1% decision is open.

## The two strict tests

For each original margin 1+P and 1−P keep its center and both outward
endpoints. Shift each by +ΔP or −ΔP respectively. Widen by the additional
numerical sensitivity on either side. For the resulting center m and
limits l,u require both

    4l − 3m > 0,       5m − 4u > 0.

This puts the center more than four times each numerical deviation
inside its limit. For a resolved miss apply the same two tests to
(−m,−u,−l), giving 3m−4u > 0 and 4l−5m > 0. Equality leaves the
corresponding sign unresolved. Both margins must pass for acceptance.
One resolved negative margin establishes a miss. Keep all other cases
open. [All 300 signed margins](conditions.csv) retain exact fractions
of stored values. The [figure](outline.png) uses the fourfold limits
from the lower margin. The table in the [report](../RING_OUTLINE.md)
gives the underlying numerical intervals.

The [independent archive tests](../../../tests/test_ring_outline_archive.py)
rebuild each signed product at the peak from the saved velocities.
They also check the two origins and both curve representations, the
two product budgets, all K,E and flow corners and both strict tests
for each sign. In the paired calculation the downward shift at the
lower point placement has central error −1.000446% and a strict lower
remainder of about −0.01397 percentage points. The leftward shift has
−0.997644% and about −0.01113 points. Neither passes the reverse tests
for a miss. The smallest strict remainder of the 38 shifted passes is
over 0.01969 points, at the narrow placement with point readings and
a downward shift. All ten original measurements and all 50 shared
translations pass.

The numerical costs combine refinements, checks and explicit floors.
Exact arithmetic on the stored numbers alone cannot certify the
physical model or every earlier quadrature.

## Replay

From the repository root on the [recorded stack](resources.txt), run

    bash docs/physics-first/r383/replay.sh

Use WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON to override
the numerical interpreter, SciPy directory and plotting interpreter.
Use fresh disk scratch, one numerical thread, 1,536 MiB address space
and 420 s per command. Verify 3,629 earlier entries, 29 R374 interruption
hashes, 218 frozen inputs and 33 result hashes before and after. Run
732 prerequisites, rebuild the 54 R379–R382 files, compare all 17 new
tables and the figure, then run 767 targeted tests. Byte identity
depends on the stack.

Stop at these five offsets on the same ten observations. Keep all
[R291 limits](../r291/PROTOCOL.md), previous failures, allocations
and rotating-water stops. The [next task](../../../SESSION_HANDOFF.md#next-task)
is separate.
