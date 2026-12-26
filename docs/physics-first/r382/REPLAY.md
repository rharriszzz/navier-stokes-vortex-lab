# Horizontal shear of a measured velocity field and its grid

[Report and figure](../RING_SHEAR.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_shear_check.py) · [Resources and hashes](resources.txt)

## Keep the original measurements

Use the [9 mm gap](../r375/REPLAY.md#keep-the-physical-reference-fixed),
2 mm core scale, 3,600 mm²/s circulation per ring and 30° tilt per ring.
Work in the x,z plane, x rightward and z upward. Keep the two signed
outlines enclosing half of the left ring’s original circulation at
release. Each outline is given. We never find it again from altered
velocities.

The [replay](replay.sh) recovers the seven R375 and six R376 direct
tables, including all 1,066 rows and costs. The four point repeats are
part of the same ten readings. Recover all 16 [R379 files](../r379/REPLAY.md),
10 [R380 files](../r380/REPLAY.md) and 16 [R381 files](../r381/REPLAY.md).
These retain the 902 rows of weights at the four placements, 2,266
velocity pairs, 60 source digests and the additive, scale and direction
decisions. Keep the 0.500 mm native pitch, integer addresses, phases,
point or square means and 0.500 mm correction. There is no added
rotation or gain.

## What the shear preserves

Use A(t) to denote the matrix with rows (1,t) and (0,1). Apply A(k)
to the velocities on both sections. Apply A(g) to the geometry, where
g = 0 for the fixed positions and g = k for the shared transformation.
For the directed tangent dl = (dx,dz), the outward normal times length
is dn = σ(−dz,dx). The facing loop runs clockwise (σ = +1) and the far
loop counterclockwise (σ = −1). Thus

    dl′ = (dx + g dz, dz)
    dn′ = σ(−dz, dx + g dz) = (dnₓ, dn_z − g dnₓ)
        = det(A(g)) A(g)⁻ᵀ dn.

Each area scales by det(A(g)) = 1. Transform the native sampling square
with each center. For a positive width its mean transforms by A(k)
because the Jacobian is constant and the same area factor occurs in
the integral and the denominator. The point limit just transforms the
velocity. Each grid cell becomes a parallelogram. Its original interpolation
coordinates, sixteen addresses and tensor cubic correction remain the
same. Linearity lets the velocity transformation pass through the
reconstruction.

Write X = ∮ uₓ dnₓ, Z = ∮ u_z dn_z, H = ∮ u_z dnₓ and N = X+Z.
These signed integrals are in mm²/s. Direct substitution gives

    u′ · dn′ = u · dn + (k−g) u_z dnₓ
    N′ − N   = (k−g) H.

The same argument applies at every node. The weights become
(wₓ, w_z − g wₓ). Their product with (uₓ + k u_z, u_z) changes by
(k−g)wₓ u_z. **At g = k this term vanishes before summation** for
any values of the common input weights and velocities, including
perturbed ones. The entire original interval therefore carries over
for the same K and E. No two independently calculated charges have
been subtracted. The result covers the full reported range without
interpolating between tested shears. It depends on transforming the
same observations, windows and contours together.

### Why circulation behaves differently

The Euclidean dot product of the two transformed vectors gives

    C = ∮ u · dl
    C′ − C = k ∮ u_z dx + g ∮ uₓ dz + kg ∮ u_z dz
           = σ(k Z − g X − kg H).

The quadratic term survives when k = g. A shear preserves areas but
can change lengths and angles. For example, at the lower point reading
the apparent facing circulation [changes](integrals.csv) by about
+0.00003222 mm²/s at the positive shared bound while N stays fixed.
If the common shear merely relabels physical coordinates, the original
dot product in those coordinates uses A(g)⁻ᵀ A(g)⁻¹ between u′ and dl′.
The recorded metric_loop uses this matrix. At every shared shear it
recovers the original circulation within 6.822 × 10⁻¹³ mm²/s.
Recomputing a half-circulation outline with the ordinary dot product
in a skewed image could change the outline and invalidate the comparison.

## Signed effect on the estimate

Keep the original [K and E intervals](../r375/endpoint.csv). The central
values are K = 1.069494664134831 and E = −8.281259801078473 mm²/s. E is
the paired area rate less the isolated rate on the facing side. With
subscripts f for facing and b for far, define the signed percentage error

    S = 100 K/E < 0                     P = S(N_f − N_b) − 100
    B = S(H_f − H_b)                    ΔP = (k−g) B.

Form the [section products](products.csv) using the signed weights and
velocity readings as exact fractions of their binary64 values. Check
X and Z on each curve, including both origins, and compare H against
the negative of the x contribution in [R381](../r381/products.csv).
For the [contrast](projections.csv), take the difference of the two
weights at each common address before multiplying by u_z. Check all 40
contrasts against [R381](../r381/projections.csv) and the section
differences. The [archive tests](../../../tests/test_ring_shear_archive.py)
also apply both endpoint signs to all 2,266 saved node pairs with
exact fractions, including the transformed weights.

At the lower point placement H_f = −960.404686 and H_b = +917.022240
mm²/s. Their difference is −1,877.426926 mm²/s, about 245 times the
magnitude of N_f − N_b. The [direction comparison](../RING_DIRECTION.md)
used both crossed products. Only one enters here. Its magnitude is
51.82% of the sum of the two measured circulations in this example.
The negative S gives B = +24,246.287735 percentage points per unit k.
A negative shear of velocities alone lowers P on all ten readings.

## Independent forward checks

The [forward integration](../../../physics_first/ring_shear_forward.py)
does not use the response weights to evaluate the altered measurements.

1. Retain each angular or Cartesian spline path with its own cuts at
   knots and grid lines. Linear mapping preserves those intersections.
   For every transformed quadrature point, solve for its integer cell
   in the mapped grid. Invert the two actual cell edges by determinants
   to recover the native coordinates. Verify unchanged cell labels,
   complete stencils and all transformed grid cells, square corners,
   point limits and correction footprints. The largest area error for
   a cell or window is below 1.777 × 10⁻¹⁵ mm².
2. Interpolate the transformed node data with the corrected tensor cubic
   or the independent polynomial fit to means. Use 12 Gauss nodes per
   split arc. Construct the outward normal from the new tangent. Check
   the inverse-transpose identity, local flux, positive orientation
   relative to the mapped center and area from half the integral of
   position against the outward element. Integrate both dot products.
   Recheck drift (250,−125) mm/s applied before the shear and integer
   relabeling (3,−2).
3. The [800 section records](integrals.csv) cover ten observations,
   both sides, peak and geometric-line origins, two curve representations,
   both shear models and five settings. Zero is recorded for each model.
   The other settings are both signed allowances and ±1/16, large checks
   of the geometry and the quadratic term. The latter are outside the
   reported allowances. Against each representation’s own R375 starting
   values and signed prediction, the largest net and Euclidean circulation
   discrepancies are below 7.522 × 10⁻¹³ and 1.379 × 10⁻¹² mm²/s.
4. The [400 estimate changes](shifts.csv) subtract each representation’s
   initial values. The shared case changes by less than 9.233 × 10⁻¹²
   points. For the velocities alone the largest discrepancy from the peak
   prediction is below 8.899 × 10⁻¹² points at the bounds and 6.724 × 10⁻⁸
   points at the large controls. These comparisons include differences
   between curves. All nonzero velocity-only discrepancies fit the added
   sensitivity. The direct zero checks stay below 3.255 × 10⁻¹³ points.
   Floating point residuals test the implementation. The proof of the
   shared identity uses no numerical cancellation.

### A manufactured contour and oblique averaging windows

On a circle of radius R = 1.24 mm centered at (2.117,−0.386) mm, take
local coordinates x,z in mm. With the constant drift above, use the
following polynomial velocities in mm/s.

    uₓ = 3x + σ(5z + 2z³) + 250
    u_z = 2z − σ(6x + x³) − 125

The exact mean of x³ over a square of width w is x³+xw²/4. Compute
the original full-square means this way. Separately integrate the
transformed fields directly over the oblique windows with three Gauss
nodes per edge direction. With q = R²/4 the mean velocity gradient on
the disk has rows (3, σ(5+6q)) and (−σ(6+3q), 2). Transform this matrix
to A(k) times the gradient times A(g)⁻¹. Its trace times area gives
N′. The upper right minus lower left entries, times σ and area, give
C′. This checks the signs independently of the node products.

Across [24 checks](circles.csv) with both senses, both paths, zero
and ±1/16 in both models, the means agree within 1.137 × 10⁻¹³ mm/s
and both integrals within 3.434 × 10⁻¹⁰ mm²/s. The [method tests](../../../tests/test_ring_shear.py)
also include a displaced ellipse, incompatible stencils and two fields
of equal circulation with different responses to shear.

## Numerical sensitivity

Retain the original [P intervals](../r375/direct_observations.csv).
For the velocity-only change charge the uncertainty in B separately.

- For H alone pass (u_z,0) through both forward measurements. Check
  [each setting](forward.csv) against the corresponding x term for
  the turned field in R381 with reversed sign. Keep the 128/256/512
  sources, radial 8/12/16, angular 32/64/128, level digits 5/9/14 and
  quadrature orders 4/8/12. The 4/6/8 node averaging rules, primitive
  and projected comparisons and remainder stay in the node costs.
  The largest reversal discrepancy is below 9.095 × 10⁻¹³ mm²/s.
- For [each origin](changes.csv) add the last absolute change in each
  refinement, the 0.00002 mm²/s floor, the change to the independent
  integration, the relabeling effect and the larger drift change.
  To the larger subtotal add the origin shift, peak product discrepancy
  and full node charge. This forward cost is below 0.000020101 mm²/s
  on all 20 section maps. The [80 products](products.csv) agree with
  their own forward values within 6.161 × 10⁻¹³ mm²/s.
- Keep at least the entire [R381 crossed section cost](../r381/uncertainty.csv).
  This retains both component budgets, the check against the charged
  original circulation and the joint product cost. With the sum W of
  absolute component weights, full weight sensitivity R including
  its 0.00002 mm floor, maximum component speed U, velocity sensitivity
  V and full node charge A, that product cost is at least

      R U + max(W V, 2 A) + R V.

  This bounds the sum of absolute component changes and hence the
  single change in H. The joint product cost is the largest on every
  [section](uncertainty.csv). It stays below 0.004898 mm²/s.
- Let T be the sum of the two section costs. Verify all four K,E
  corners against the scale interval. Use its largest magnitude s_max
  and greatest distance δs from S. The [slope cost](response.csv) D
  covers

      s_max T + δs (|H_f| + |H_b|) + |B − S(H_f,direct − H_b,direct)|.

  The first term includes changes in the scale multiplying changes in
  the flux. The last term uses the separate peak forward integrals.
  D is below 0.442777 points per unit k. Check the signs of each H
  and of B at more than four times their costs.

Round positive costs outward. The numerical sensitivities depend on
refinements and floors. Exact comparisons of archived numbers cannot
certify every underlying quadrature or the physical field.

## Which shears pass?

For each original margin 1+P and 1−P retain center m and outward limits
l,u. The largest loss of the center on either margin over |k| ≤ b is
|B|b. The additional numerical deviation on either side is at most Db.
These functions are linear in b. Require

    4l − 3m > (|B| + 4D)b,       5m − 4u > (|B| + 4D)b.

Only the numerical deviation gets the factor of four. At g = k both
right sides are exactly zero. The [conditions](conditions.csv) contain
both shared remainders and the shifted centers, endpoints and remainders
for velocity shear alone. For the latter, the open cutoff t is the
smallest of the four left sides divided by |B|+4D. The inclusive bound
is (ceil(10¹⁰ t)−1)/10¹⁰. This excludes an exact tie on the reporting
grid. A nonpositive margin or no positive reporting step gives no
positive allowance.

The [summary](summary.csv) covers every smaller magnitude of either
sign. For point readings at the lower placement the values in percentage
points satisfy the following outward comparisons.

| Quantity | Bound |
|---|---:|
| Smaller original strict margin | > 0.0154661442576 |
| Deterministic loss at 0.6378 ppm | < 0.015464282318 |
| Added numerical sensitivity | < 0.000000282403 |
| Smaller strict remainder at 0.6378 ppm | > 0.000000732328 |
| Smaller strict remainder at 0.6379 ppm | < −0.000001692477 |

The [independent calculation](../../../tests/test_ring_shear_archive.py)
rebuilds the scale, H and the asymmetric margins from the original
tables. It solves the four equalities separately with exact fractions.
For each t = p/q it checks the greatest permitted integer step by
dividing 10¹⁰ p−1 by q and taking the integer quotient. In all ten
cases 4l−3m on the lower side reaches zero first. All 40 inequalities
pass at the reported values. For every reading equality is excluded
and the next 0.0001 ppm step loses the guarantee. The first open
cutoff lies between **0.63783020 and 0.63783021 ppm**. No failure of
a physical measurement follows.

## Replay

From the repository root on the [recorded stack](resources.txt), run

    bash docs/physics-first/r382/replay.sh

Override WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON as
needed. Use fresh disk scratch, one numerical thread, 1,536 MiB
address space and 420 s per command. Verify the 3,413 previous entries,
29 R374 interruption hashes, 191 inputs and 25 result hashes before
and after. Run 696 prerequisites, rebuild R379–R381, compare the
11 new tables and [figure](shear.png) and run 732 targeted tests.
The 54 byte comparisons depend on the stack.

Stop at these ten readings. Retain the [R291 limits](../r291/PROTOCOL.md),
rotating-water stops and all prior failures. The [next task](../../../SESSION_HANDOFF.md#next-task)
is separate.
