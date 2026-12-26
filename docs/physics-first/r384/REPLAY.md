# Replaying the opposite outline shifts

[Report and figure](../RING_OPPOSITE.md) · [Plan](PLAN.md) · [Frozen inputs](inputs.sha256) · [Driver](../../../physics_first/ring_opposite_check.py) · [Timings and result hashes](resources.txt)

## What the two arrows mean

Use the [R375 reference](../r375/REPLAY.md#keep-the-physical-reference-fixed).
At the 9 mm release both rings have a 2 mm core scale, 3,600 mm²/s
circulation and a 30° tilt. Take the facing and far sections of the
left ring in the laboratory plane. Positive x is right and positive z
is up. The original curves enclose half the original circulation at
release. Translating a copy of a curve generally changes its enclosed
circulation. We make no adjustment to recover that amount.

Write d for the displacement of the facing outline, in micrometres in
the tables and millimetres in the integrals. Use only zero and ±1 µm
on each axis separately. In [summary.csv](summary.csv), dx_um and dz_um
give d. The far columns give −d and the relative columns give 2d.
This is the change in the vector from the far tracing to the facing
tracing. No distance between the two physical rings changes.

For outward flows F and B on the facing and far sides, put

    N₀ = F(0) − B(0)
    C(d) = F(d) − B(d) − N₀
    O(d) = F(d) − B(−d) − N₀.

C denotes the change under equal shifts and O the change under opposite
shifts. Both are signed, in mm²/s. The [comparison](comparison.csv)
holds d fixed on the facing side. Its zero rows are controls and
contribute to neither count of 40.

## Recover the sections

Run the 767 earlier tests and recover the [ten original observations](../r375/direct_observations.csv).
The [four point values](../r376/direct_observations.csv) repeat four of
the ten. R379 reconstructs all 13 direct tables. Reproduce 72 generated
files through R383, including the [earlier decisions](../r383/summary.csv).
Recover 902 addresses across four placements, 2,266 velocity pairs over
the ten observations and 60 source digests. The two patches use one
aligned lattice of pitch h = 0.500 mm. Keep the full-square correction
for all four actual widths, including zero. No additional velocity
perturbation enters this comparison.

The [input checks](../../../physics_first/ring_opposite_inputs.py) compare
all 960 support records before using each layout. Neither the grid nor
the outline shapes change from the [two earlier translation tests](../r383/REPLAY.md#moving-only-the-outlines).
The entire 4 by 4 stencil fits with more than 0.012649 mm clearance.
Retain both peak and geometric-line origins, the angular curve and
the 512-piece Cartesian spline, each with its own grid crossings, knots
and periodic seam. Keep the 2 × 10⁻⁵ rad limit on the difference in
independent cuts. Verify the orientation and the original sampling
windows. Keep all 128/256/512 source, 8/12/16 radial, 32/64/128 angular,
5/9/14 level-digit, 4/8/12 Gauss and 4/6/8 square-averaging checks.

Read the [signed section products](../r383/integrals.csv) and the
[peak weights](../r383/weights.csv), including zero entries. Rebuild
all four projections on both sides and verify the signed x and z
products as exact fractions of the archived binary64 values. The
[decision routine](../../../physics_first/ring_opposite.py) first
reconstructs every field of the earlier response, summary and margin
tables. It then selects the opposite far row, keeping its own error
charges. At zero the original intervals stay unchanged.

## Three independent ways to check the subtraction

**1. Combine before summing.** For each node i, let W be the signed
two-component weight in mm. Before multiplying by the velocity at i
form W_F(d) − W_B(−d), treating missing contributions as zero. Require
identical velocities if the two patches share an address. Subtracting
the exact section products gives the same result. The [200 projections](projections.csv)
cover two origins and two representations for all 50 assignments.

For a nonzero shift let t = ±1/500 be the signed step in grid cells.
Use the [divided weights](../r383/REPLAY.md#checking-cancellation-before-integration)
computed on each section with its own signed step. At each address,

    W_F(d) − W_F(0) =  t Q_F(d)
    W_B(−d) − W_B(0) = −t Q_B(−d).

The weight for the change O(d) is therefore t **times the sum**
Q_F(d) + Q_B(−d). Reversing the sign twice is essential. The [50 checks](divided.csv)
compare this expression with the difference of the endpoint vectors.
The largest sum of absolute coefficient discrepancies is below
8.160 × 10⁻¹⁴ mm. The largest difference in flow is below
6.056 × 10⁻¹⁴ mm²/s.

**2. Reconstruct velocities first.** The [independent forward route](../../../physics_first/ring_opposite_forward.py)
uses finite differences of the four readings at indices −1, 0, 1, 2.
For a polynomial a + by + cy² + ey³ the unit-cell mean at index j is

    mⱼ = a + c/12 + (b + e/4)j + cj² + ej³.

Recover e from the third difference divided by six, c from the centered
second difference divided by two, b from (m₁−m₋₁)/2 − 5e/4 and a from
m₀ − c/12. Apply this inverse along z then x. Evaluate on each section’s
own split arcs with Gauss nodes measured from the arc midpoint. With
σ = +1 for clockwise facing and −1 for counterclockwise far, integrate

    N = σ ∮ (u_z dx − uₓ dz),       L = ∮ (uₓ dx + u_z dz).

The [1,200 pairs](forward.csv) check all 2,400 prior forward integrals.
The largest pair discrepancy is below 1.452 × 10⁻¹³ mm²/s. The section
circulation discrepancies stay below 1.137 × 10⁻¹² mm²/s. Comparing
the four signed weight projections to this calculation gives a maximum
net discrepancy below 2.492 × 10⁻¹³ mm²/s. The error in the change
is below 3.649 × 10⁻¹³ mm²/s.

For the matched control only, translate both outlines, the windows
and all nodes by the same d. The coordinates relative to the cell
corners, data and line elements are invariant, so each integral
is unchanged. The matched net gap is below 1.969 × 10⁻¹³ mm²/s.
The largest change under drift (250,−125) mm/s is below 2.630 × 10⁻¹³
mm²/s. Relabeling the phase by (3,−2) cells gives zero difference.

**3. Remove one side exactly.** On each original path, merge the
cuts for the positive and negative translations. Subtract the two
interpolated velocities at a common parameter before integrating.
For d pointing right or up the resulting spans must satisfy

    B(d) − B(−d) = O(d) − C(d)
    F(d) − F(−d) = C(d) − O(−d)
    O(d) + O(−d) = C(d) + C(−d).

The last identity is exact for the stored products. Its common sum
need not vanish. The [80 comparisons](cancellation.csv) also verify
the sum and difference of the spans against the corresponding changes
between sign assignments. All net discrepancies stay below
3.384 × 10⁻¹³ mm²/s. This calculation does not assume linear response
or drop the even part.

## A case where both outlines use every address

Use the [same manufactured polynomial](../r383/REPLAY.md#manufactured-translations)
with its field sign fixed at +1 for both traversals. Take the unit
circle at (−0.25,0.125) mm with opposite orientations. Use the same 81
addresses for each. For facing translation (x,z) mm and far translation
(−x,−z) mm, the even terms and all width terms cancel. The expected
flux difference is π(4x−8z). The **sum** of circulations is π(8x+4z)
because reversing traversal flips the circulation. Equal displacements
give zero flux difference.

The [40 circle pairs](circles.csv) cover four widths, both geometric
representations and all five displacements. There are four tangencies
at zero, two after moving a circle alone. Every discrepancy stays below
4.623 × 10⁻¹³ mm²/s. The scientific agreement limit remains 10⁻⁸
in the applicable units. [Method tests](../../../tests/test_ring_opposite.py)
also check all tensor monomials through cubic, partial overlap, missing
support, wrong signs even with zero velocity, ties and unresolved ratios.

## How the limits travel with each section

The [section costs](../r383/uncertainty.csv) attach to a side and its
actual displacement. Carry the two original [ways of charging the change](../r383/REPLAY.md#two-ways-to-charge-the-change).
Both include the last refinements, independent projection, origin
change, drift and relabeling. The weight and net floors remain 0.00002 mm
and 0.00002 mm²/s. For weight norm W, weight radius R, maximum component
speed U, velocity radius V and node charge A, retain

    B(W,R) = R U + max(W V, 2 A) + R V.

Keep the larger prior and forward budgets. Round all nonnegative
contributions outward. Verify the [node terms](../r380/nodes.csv)
including the last source change and the original averaging checks.

- **Paired** uses the same curve and node velocities for each copy.
  Multiply the full divided product cost by |t|. Its weight radius
  includes at least both endpoint weight radii and the largest
  discrepancy in the divided identities. Retain both unscaled forward
  costs, an additional 2 A and the discrepancies with both independent
  evaluations of the change.
- **Separate** retains the full product budget for each endpoint,
  including the earlier total if larger. Add the two charges. Allowing
  unrelated weight errors at both endpoints increases the uncertainty
  of the change to 0.24208–0.24360 percentage points. The central
  estimate stays the same.

Write T for the sum of the two section charges. Do not cancel any
numerical costs when the flows cancel. The stored K = 1.069494664134831
and E = −8.281259801078473 mm²/s give S = 100 K/E. The signed changes
in the estimate and its percentage error are K O(d) and S O(d).
The positive slowing in the report is the negative of the signed
estimate. Add each change to its own [original interval](../r375/direct_observations.csv).
For the change in percentage points the [additional cost](response.csv)
uses the original scale interval for S′ and the direct common-arc
change D from the two R383 sections.

    max |S′| T + max |S′−S| (|ΔF|+|ΔB|) + |S O(d) − S D|

Use K in the same expression for the signed estimate. The independent
finite-difference route checks this result without changing the
input budgets. The largest paired addition is below 0.001551 points.
The [standard-library audit](../../../tests/test_ring_opposite_archive.py)
checks 64 combinations of the bounds on K, E, both initial flows and
both flow changes in each of 100 rows, including controls.

## Reading the decisions

For percentage error P, update the original margins 1+P and 1−P
by adding and subtracting the change and widening both limits. With
center m and endpoints l,u require both 4l−3m > 0 and 5m−4u > 0.
For a miss require both 3m−4u > 0 and 4l−5m > 0 on at least one
margin. Both margins must pass for acceptance. Equality never resolves
a sign. [All 200 signed margins](conditions.csv) retain the exact
fractions. The summary gives the smallest forward test in
strict_remaining. The decision_clearance column gives the remaining
room for the conclusion actually reached, including the reverse tests
for a miss. An empty clearance denotes an unresolved case.

Among nonzero assignments, the paired calculation gives 20 passes and
20 misses. At Upper with full squares the upward facing shift gives
the closest pass, with 0.47121 points of clearance. The leftward
facing shift there gives the closest miss, with 0.59459 points.
The separate calculation resolves all ten downward misses and leaves
the other 30 open. Its smallest clearance for a miss exceeds 0.19203
points. The [figure](opposite.png) shows the paired results. Each
group uses the report’s ten readings in table order. Its labels give
the range of central percentage errors. Bars include four times the
larger numerical deviation on either margin.

For changes with magnitudes a (equal) and b (opposite) in percentage
points and respective costs x and y, the central ratio is b/a.
The [comparison](comparison.csv) bounds it below by
max(0,b−4y)/(a+4x) and above by (b+4y)/(a−4x) where the denominators
are positive. Omit undefined ratios. With the paired costs the
smallest lower ratio is above 28.41 horizontally and 44.37 vertically.
The smallest gap between the fourfold magnitude intervals is above
0.74898 percentage points. No ratio at zero or continuous tolerance
is inferred.

## Replay

From the repository root on the [recorded stack](resources.txt), run

    bash docs/physics-first/r384/replay.sh

The [script](replay.sh) creates fresh disk scratch. WATER_PYTHON,
WATER_SCIPY_PATH and WATER_PLOT_PYTHON override the numerical
interpreter, SciPy directory and plotting interpreter. Use one
numerical thread, 1,536 MiB address space and 420 s per command.
Verify 3,880 prior entries, 29 R374 interruption hashes, 252 frozen
inputs and 23 result hashes before and after. Run 767 prerequisites,
compare the 72 earlier generated files and the nine new tables and
figure byte for byte, then run all 803 targeted tests. Byte identity
depends on the stack.

Stop after these assignments on the ten maps. Keep all [R291 limits](../r291/PROTOCOL.md),
earlier failures, spent allocations and rotating-water stops. The
[next comparison](../../../SESSION_HANDOFF.md#next-task) is separate.
