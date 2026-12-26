# A rotation of the reported velocities relative to known outlines

[Report and figure](../RING_DIRECTION.md) · [Frozen plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_direction_check.py) · [Timings and checksums](resources.txt)

## The same ten observations

Use the [9 mm gap](../r375/REPLAY.md#keep-the-physical-reference-fixed),
2 mm core scale, circulation 3,600 mm²/s and tilt 30° per ring. At
release take the two signed outlines enclosing half the original
circulation on the left ring. Use laboratory x rightward and z upward.
Keep the [four grid placements](../r379/REPLAY.md#recover-the-measurement-first),
the actual point or square readings, pitch 0.500 mm and the full-square
inverse. With zero gain error apply one constant angle θ to all velocity
vectors on both sections. No positions or outlines change.

    u′ = (uₓ cos θ − u_z sin θ, uₓ sin θ + u_z cos θ)

The [replay](replay.sh) rebuilds the seven R375 direct tables and six
R376 point tables, all 1,066 rows including costs. The four point repeats
belong to the ten observations. Reproduce the 16 [R379 files](../r379/REPLAY.md)
and 10 [R380 files](../r380/REPLAY.md) byte for byte, including the
independent projections, affine and disk controls, 902 weight rows,
2,266 node readings, 60 source digests, signed component products and
the scale decisions. Use the same 128/256/512 source grids from the
Gaussian line velocity. The earlier 4/6/8 point square quadrature per
axis, primitive, projection, integer checks and full node costs still
apply. Read stored decimals as round-trip binary64 values. Treat the
resulting numbers as exact fractions for products and decisions.

## Which signs enter the difference?

The facing loop runs clockwise in the x,z plot (σ = +1, plane normal
+y), the far loop counterclockwise (σ = −1, plane normal −y).
For a tangent element dl = (dx,dz), define J(x,z) = (−z,x).
Each outward normal element is σ J dl. Its dot product with the
displacement from the origin of the loop is positive. The [orientation
checks](products.csv) also give negative signed x,z area facing and
positive area far. Let N be the net outward flow and C the circulation,
both in mm²/s, using the indicated direction on each loop.

    N = ∮ u · σ J dl                C = ∮ u · dl
    N′ = N cos θ + σ C sin θ       C′ = C cos θ − σ N sin θ

The crossed term follows from Ju · J dl = u · dl. Since both measured
C values are positive, **subtracting the far net adds the circulations**.
Use the grid measurements of C. The exact half-circulation target of
1,800 mm²/s determines the outlines but replacing either measurement
with it would change the result.

Keep K = 1.069494664134831 and E = −8.281259801078473 mm²/s, with
their original [intervals](../r375/endpoint.csv). E is the paired
area rate minus the isolated rate. Subscripts f and b mean facing
and far. P is the signed error as a percentage of the initial slowing.

    S = 100 K/E < 0                    P = S(N_f − N_b) − 100
    A = S(N_f − N_b)                   B = S(C_f + C_b)
    ΔP = A(cos θ − 1) + B sin θ

For the [lower point reading](response.csv), A is 99.022815 and B is
−46,786.044061 percentage points. The slope at zero is about −0.046786
points per microradian. For a common positive angle, the facing net
rises, the far net falls and the negative scale makes ΔP negative.
At +0.3305 µrad the cosine term contributes about −5.41 × 10⁻¹² points.
It has the same sign at −0.3305 µrad.

## Independent checks on the geometry and readings

1. Rebuild angular weights and independent Cartesian spline projections
   for the peak and geometric-line origins. On each section take exact
   sums of −wₓ u_z and w_z uₓ. Also subtract far weights from facing
   weights at each common integer address before multiplying. Verify
   every archived coefficient and [all 40 contrasts](projections.csv)
   with the corresponding projections. Require identical readings at
   shared nodes. The two patches are disjoint at these placements.
2. Pass each component of J(u) through the [forward measurement](../../../physics_first/ring_direction_forward.py)
   without using its weights. The angular route uses the original
   corrected tensor cubic. The spline route independently fits cell
   polynomials to means. Split both at grid crossings and knots.
   The signed integral needs no additional splits at zeros of the
   normal flow. The R375 one-way flows retain those splits. Compare
   the [160 products](products.csv) with their matching integrals.
   All discrepancies are below 6.161 × 10⁻¹³ mm²/s. Against the
   [original integrals](../r375/direct_budgets.csv), maximum weighted
   net and signed circulation discrepancies are below 1.692 × 10⁻¹³
   and 1.083 × 10⁻¹² mm²/s. Keep all [480 paired comparisons](refinements.csv)
   with the original settings, including the coarsest quadrature.
3. Rotate the actual node pairs at zero, both signed allowances and
   ±1/16 rad. The larger turn checks the cosine contribution and lies
   far outside the reported allowances. Verify [both integrals](rotations.csv)
   on each side, curve and origin against the two identities above.
   Include drift (250,−125) mm/s before rotation and relabeling by
   (3,−2). The [200 changes](shifts.csv) subtract the original
   direct flows using each representation. Their differences from
   the peak weight prediction stay below 9.655 × 10⁻¹² points at
   the bounds and 1.289 × 10⁻⁷ points at the larger control angles.
   The latter include the difference between the two curves. Zero
   remains within 3.255 × 10⁻¹³ points of zero.
4. On a [displaced circle](circles.csv) of radius 1.24 mm centered
   at (2.117,−0.386) mm, use displacement r from its center and
   velocity 1.75 r − σ 6 Jr plus the constant drift. Each affine
   square mean equals its central value. For area D the starting net
   is 3.5 D and the loop integral is 12 D. Both signs and both curves
   at zero and ±1/16 rad agree within 3.712 × 10⁻⁹ mm²/s.
5. A proper coordinate rotation applied to positions, velocities and
   line elements preserves dot products and commutes with J. Rotate
   the whole sampled measurement by 90°, exchanging the two coordinate
   arrays and reversing one index together with its data. Recompute
   interpolation, crossings and integrals in the rotated coordinates.
   Across [80 checks](coordinates.csv), both integrals agree within
   4.548 × 10⁻¹³ mm²/s. This frame check leaves the grid attached to
   the measured geometry. The velocity-only error does not.

## Charging the response uncertainty

The original [ten intervals for P](../r375/direct_observations.csv)
remain unchanged at zero angle. Add uncertainty in ΔP separately.
Use the [R380 product and integration checks](../r380/REPLAY.md#two-checks-on-numerical-sensitivity)
for each coefficient. The signed permutation J preserves the maximum
absolute velocity component U, its sensitivity V, the weight norm W
(sum of absolute components) and its full change R. On each side, with
the original full node charge H, the joint flux cost is at least

    R U + max(W V, 2 H) + R V.

This includes the product of the two uncertainties. The [forward
integrals](forward.csv) retain variations in source count 128/256/512,
radial order 8/12/16, angular count 32/64/128, level digits 5/9/14
and Gauss order 4/8/12. For each component and origin add the last
absolute changes to the 0.00002 mm²/s floor, alternate integral change,
integer change and larger drift change. Add the larger [origin subtotal](changes.csv),
origin shift, product discrepancy and H. Add the two components.
The independent change stays below 4.296 × 10⁻⁸ mm²/s. Take the
largest of the product cost, forward cost and the radius covering
the [R375 charged interval](../r375/direct_charged.csv) about the weighted
value. Reverse both endpoints for −C_b. The product cost is largest
on all [20 crossed section measurements](uncertainty.csv).

For each coefficient separately, T is the sum of the two section
costs and M is the sum of magnitudes of all four section components.
Use s_max, the largest magnitude in the scale interval, and δs, its
largest distance from S. Verify all four K,E corners. The [scaled cost](charges.csv)
is at least

    s_max T + δs M + discrepancy with the direct central identity.

The reference for A is 100+P, and for B it is S times the sum of
the original measured circulations. Retain at least the R380 cost
for A. The resulting D_A and D_B are below 0.136916 and 0.741173
points respectively. Positive costs round outward. These are
sensitivity estimates from numerical refinements and floors.
The exact inequalities below apply to those inputs. They do not
certify the physical field or every earlier quadrature.

## Which angles pass?

Use both [original signed margins](../r380/REPLAY.md#how-the-open-cutoffs-work)
1+dP with d = +1 for the lower limit and −1 for the upper.
For a symmetric radius b, either sign of θ is possible. At a given
t = |θ| the worse sign makes the sine contribution to the loss
positive. Over 0 ≤ t ≤ b ≤ 1 rad define

    L_d(b) = max [dA(1−cos t) + |B| sin t]
    U(b)   = D_A(1−cos b) + D_B sin b.

L_d bounds the loss of central margin. U bounds the increase in
either numerical deviation over the entire interval. Both terms of
U are nondecreasing here. With center m and limits l,u from R375,
the [two strict tests](conditions.csv) on each margin are

    4l − 3m > L_d + 4 U             5m − 4u > L_d + 4 U.

Only the numerical cost gets the factor of four. Subtract L_d from
the center and both endpoints, then widen by U on each side.

For a = dA ≥ 0 the maximum is at b. For a < 0 the derivative
a sin t + |B| cos t decreases. If it crosses zero, include the
maximum a + √(a²+B²). Use an integer square root bracket and include
that peak as an upper bound whenever the endpoint derivative is
uncertain. The [method tests](../../../tests/test_ring_direction.py)
include an exact interior maximum with a = −4 and |B| = 3. For all
ten actual readings even |B|(1−b²/2) − |A|b is positive through
the next tick. Both signed losses therefore peak at the endpoint.

The [rational calculation](../../../physics_first/ring_direction_bounds.py)
bounds sin b and 1−cos b directly by successive alternating partial
sums of ten and eleven terms, rounded outward to multiples of 10⁻³⁶.
No subtraction of nearly equal floating point numbers enters the
angle decision. Keep [both endpoints](angles.csv) for each function.
Binary search the reporting grid in steps of 10⁻¹⁰ rad. Accept a
tick only if the upper costs pass all four strict inequalities.
Exact equality is excluded. A straddling interval is unresolved.
A nonpositive initial allowance cannot yield a positive reported
radius. Verify the next tick using **lower** costs as well.

All 40 strict inequalities pass at the reported radii. The next tick
exceeds at least one strict budget on the lower margin in every case.
Hence each open cutoff lies strictly between its two listed ticks.
For the limiting row the [summary](summary.csv) gives these bounds
in percentage points, rounded outward.

| Quantity | Bound |
|---|---:|
| Smaller original strict margin | > 0.0154661442576 |
| Deterministic loss at 0.3305 µrad | < 0.015462787568 |
| Additional numerical sensitivity | < 0.000000244958 |
| Smaller strict remainder at 0.3305 µrad | > 0.000002376859 |
| Smaller strict remainder at 0.3306 µrad | < −0.000002302041 |

For degree conversion, enclose π by the alternating series for
16 atan(1/5) − 4 atan(1/239). Round 180b/π down to 10⁻⁹ degree
using the upper π bound. Check the next degree digit with the lower
π bound. The [independent archive tests](../../../tests/test_ring_direction_archive.py)
use half-angle identities, a separate derivative bound, the original
margins and π = 4[atan(1/2)+atan(1/3)]. They use only the standard
library and check all 80 inequalities across both steps.

### An independent check of the open cutoffs

The archive test also solves each inequality without searching the
reporting grid. Through the first crossing the losses are increasing,
so the strict cost at the endpoint is X(1−cos b) + Y sin b, where
X = dA + 4D_A and Y = |B| + 4D_B. Let m₀ be one of the two original
strict margins. With h = tan(b/2), the equality becomes

    (2X − m₀) h² + 2Y h − m₀ = 0
    h = m₀ / [Y + √(Y² + m₀(2X − m₀))].

Bracket the square root by integer arithmetic and use alternating
bounds for 2 atan h. Check monotonicity through each bracket using
the derivative bound above. In every row 4l−3m on the lower side
reaches equality first. All ten first crossings lie strictly between
the reported radius and the next step. The tightest lies between
**0.33055079 and 0.33055080 µrad**. That precision checks the rounding
of the calculation on its stored inputs.

## Replay

From the repository root, on the [recorded stack](resources.txt), run

    bash docs/physics-first/r381/replay.sh

The script creates fresh disk scratch. Override WATER_PYTHON,
WATER_SCIPY_PATH and WATER_PLOT_PYTHON if needed. Keep one numerical
thread, 1,536 MiB address space and 420 s per command. Check 3,224 prior
entries, 29 R374 interruption hashes, 161 inputs and 28 result hashes
before and after. Run 657 prerequisite tests, replay R379 and R380,
then compare the 15 new CSVs and [figure](direction.png) byte for byte
and run 696 targeted tests. Byte equality depends on the stack.

Stop at this comparison. All [R291 limits](../r291/PROTOCOL.md),
rotating-water stops and historical failures stand. The
[next task](../../../SESSION_HANDOFF.md#next-task) is separate.
