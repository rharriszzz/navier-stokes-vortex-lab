# A common numerical value for every reuse

[Report](../RING_CONSISTENT.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_consistent_check.py) · [Checks](resources.txt)

## Exactly recover one section at a time

For each of the ten maps and each section keep [16 terms](terms.csv).
Write their central values as h and their costs as q, in mm²/s for
the unit moves. Use x and z for the two translation slopes per µm,
r1 through r4 for the four positional remainders and e01 through e34
for the ten residuals indexed by increasing position. Residuals have
zero center. For each k allow −4qₖ ≤ δₖ ≤ 4qₖ. A term has a single
value hₖ+δₖ in both readings of a comparison. Allow all combinations
of these bounds and separate terms on the two sections. This assumption
concerns the numerical terms only.

- Negate [response](../r394/slope_uncertainty.csv) and divide by
  1,000. Divide full_cost by 1,000 without negating. The minus sign
  follows the [R394 convention](../r394/REPLAY.md#what-is-charged).
- Use [remainder and full_cost](../r394/moves.csv) for each position.
  The original position 0 has no remainder.
- Use [residual](../r394/sections.csv) for the cost of the corresponding
  edge. It changes sign with the orientation. No new residual is added.

For a move i to j, form an integer vector a. Its slope coefficients
are the final minus initial offsets in µm. Add +1 on rⱼ and −1 on rᵢ
where nonzero positions apply. Include +1 on the residual for i < j
or −1 for j < i. If i = j the vector is zero. Check the sign reversal
and the separate slope and remainder contributions. Recover exactly
the 200 signed centers a·h and costs Σ|aₖ|qₖ. Include all 250
assignments and 3,000 pairs in the [R395 reconstruction](../r395/readings.csv).
Use the same records, one-based ids, groups and orientations as
[R396](../r396/REPLAY.md). Assignment numbers use 5f+b for facing
position f and far position b, with positions 0 to 4 denoting the
original, left, right, down and up.

## Equality under the common terms

[Implementation](../../../physics_first/ring_consistent.py) · [Orientations](orientations.csv)
Given a and b on the same section, test a·(h+δ) = s b·(h+δ).
Here s is +1 or −1. Define

    c = a − s b
    D = c·h
    P = Σ (|aₖ|+|bₖ|) qₖ
    B = Σ |cₖ| qₖ.

The separate ranges intersect if |D| ≤ 4P. Since B ≤ P, a
previously separated orientation cannot be recovered by sharing.
Check every same-map combination and require exactly the [saved
orientation lists](../r396/contacts.csv) under the separate test.
For the 1,479 surviving orientations record D, P, B, the three
contributions to P−B from slopes, positions and residuals, and the
gap |D|−4B for each section. Positive means strict separation. The
box is closed. If B = 0 the value is fixed, including exact identities.

For B > 0, the following discrepancies attain equality when |D| ≤ 4B

    δₖ = −(D/B) sign(cₖ) qₖ.

Use zero for terms with cₖ = 0. This gives a constructive solution
because c·δ = −D. The triangle inequality proves that |D|/B is
the smallest cost multiplier for the section. With B = D = 0 use
zero for the multiplier and all discrepancies. For B = 0 and D ≠ 0
the multiplier is undefined. Substitute the same values into both
original expressions. Save the resulting common reading in the
alert orientation when possible. For strict separation take the
opposite extremum to D, with δₖ = −4 sign(D) sign(cₖ) qₖ. Check
that the distance is still strictly positive and equals the gap.

## Two sections and two groups

[Links](links.csv) · [Summary](summary.csv) · [Disjoint links and covers](certificates.csv)
For a fixed orientation both sections must admit a solution. The
sections use distinct terms. The required multiplier is the larger
of their two minima. For magnitudes permit an independent reversal
of either side. For signed readings permit only same and both with
arbitrary reader order, and only same for a known original. Keep
one link per pair of records. The gap on a link is the minimum over
previously overlapping orientations of the larger of the two signed
gaps. If no orientation qualified in R396 the field is empty.
Choose a feasible orientation with smallest multiplier, preferring
same, both, far and facing in that order on ties.

Compare all 14,925 same-map links between alert and accurate records
for two tracings, and all 1,380 for the known original. Recover every
R396 same-map contact and retain the 71 exact magnitude matches.
Check [matching and cover certificates](../r395/REPLAY.md#disjoint-conflicts)
for the feasible links. The graph combines individually feasible
links. It gives no common choice of numerical terms across links.
The solution for a single link does extend to all the unused terms
by assigning zero discrepancies to them. It makes no claim about
lower-level weights, shared physical errors or experimental noise.

[Method tests](../../../tests/test_ring_consistent.py) check all
vertices of 1,458 small boxes, reversal, fixed values, reused edges,
zero cost, exact ties and near ties. [Independent archive checks](../../../tests/test_ring_consistent_archive.py)
use sparse signed sums. Obtain extrema by direct substitutions in
both original readings. Interpolate between extremizers to find a
common value, check all saved costs and savings, classify from these
values and verify every matching and cover. Test identification of
only the slope terms separately. Here this gives the same link sets
as identifying all reused terms in each of the four comparisons.

## Clean replay

Run separately from the root of a clean export in the order shown.

    bash docs/physics-first/r397/replay.sh maps
    bash docs/physics-first/r397/replay.sh traces
    bash docs/physics-first/r397/replay.sh comparisons
    bash docs/physics-first/r397/replay.sh response

[Replay](replay.sh) · [Shared definitions](../r387/phases.sh)
Set WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON to override
the recorded paths. Use disk scratch, one numerical thread, 1,536 MiB
address space and 420 s per command. Verify 9,296 previous entries,
29 interruption hashes, 557 inputs and 16 result hashes before and
after each phase. Pass 1,160 prerequisite and 1,182 targeted tests.
Reproduce 13 direct tables, 207 prior products, five new tables
and one figure byte for byte. Preserve the [stops](PLAN.md).
[Next task](../../../SESSION_HANDOFF.md#next-task)
