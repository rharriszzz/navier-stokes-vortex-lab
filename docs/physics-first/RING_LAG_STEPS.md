# Can paired calibration steps settle a saved record?

**Scientific R432 · Request R445 · 30 December 2026 UTC**

**Yes, if we can verify that the two steps have the same magnitude.**
In one modeled example two saved counts suffice where even
four could otherwise agree. In another, one count suffices
where four would otherwise be needed. In neither case do we
have to locate either edge of the direction band exactly.

The distinction is testable. Move a reference pattern in opposite
directions from a checked zero. If both moves cover the same distance,
the readings have to allow **one distance**. Testing each reading
separately can admit two different distances and give a different
answer about what was saved.

![In A the shared step raises the minimum negative edge distance from 0.10 to 0.15 µm. In B it lowers the strict upper limit from 0.25 to 0.20 µm. The first change protects two counts and the second protects one.](r432/lag_steps.png)

## What we want to distinguish

On one of ten modeled 9 mm maps, two tracings give two estimates
of how much the partner slows a vortex ring's initial spreading.
In an **accurate pair**, both estimates come within 1% of that
modeled slowing. In an **incompatible pair**, no one value fits
both to 1% even with numerical allowances. Could these two
kinds of pair leave the same record on the same map?

Keep both starting heights and four signed movements on a
stationary grid with 0.8 µm between marks. At each side, count
the steps across the 1 µm reference gaps below and above the
center. The choices in order are to save none of those counts,
the lower facing count, that count and the upper far count, or
all four counts. A separation rules out this particular ambiguity.
It cannot certify accuracy or recover discarded counts.

The figure also requires agreement on both signed changes in
circulation. This leaves [three candidates](r432/geometry.csv)
after checking movements, one on Narrow at each averaging width
of 0, 0.1875 and 0.5 mm. The [reader](r432/REPLAY.md#reader)
also handles positions alone, known or hidden horizontal alignment
and the separate comparison with an identified original. Check
the calibration first, then the observed record. An impossible
history, an impossible target and a missing signed link all have
different meanings from a separation.

## What the two moves tell us

The offset is the far vertical grid phase minus the facing one.
A full grid step gives the same alignment. Use offsets from
−0.4 up to but excluding +0.4 µm. Either half step gives −0.4 µm.

Suppose the direction is called *unresolved* from −m to +p,
including both ends. A negative or positive answer must be
strictly beyond its edge. The [last study](RING_LAG_EDGES.md)
assumed m and p known. Now let them be unknown but fixed
through all calibration steps and the observation in hand.
Each reading may differ from its true offset by a stated amount
around the circle. The direction describes the true offset.

### A · Two counts can suffice

The target reads negative, −0.175 ± 0.0255 µm. In this
[example](r432/REPLAY.md#example-a) the decisive distance is
m = 0.15 µm. Below it even all four counts can agree.

* Both calibration steps are unresolved. The positive reading
  permits magnitudes from 0.15 to 0.20 µm. The negative reading
  permits 0.10 to 0.20 µm.
* Sharing a magnitude puts **both** edges at least 0.15 µm
  from zero. A second exact pair at 0.20 µm resolves in both
  directions, so both edges must lie strictly closer than 0.20 µm.

Every remaining band requires just the two selected counts.
Allow different magnitudes and m can fall to 0.10 µm.

### B · One count can suffice

The target reads unresolved, +0.35 ± 0.25 µm. The true offset
has magnitude at most 0.20 µm. The reading wraps around, leaving
[one negative point](r432/REPLAY.md#example-b), −0.20 µm, and
the positive interval from 0.10 through 0.20 µm.

* An unresolved pair at exactly 0.10 µm puts both edges at
  least that far from zero.
* In a second pair both signs resolve. The positive reading
  allows 0.15 to 0.20 µm and the negative reading 0.15 to
  0.25 µm. Their common upper limit is 0.20 µm. The edges
  must be **strictly closer**.

That excludes the lone negative point. The lower facing count
suffices throughout. Checking the steps separately lets m reach
0.20 µm. So does mistakenly including the upper endpoint.
Either way, all four counts are then needed for a guarantee.

The measurement matters. In B with positions alone, the same
calibration requires two counts when horizontal alignment is
hidden. One suffices when it is known. The [worked records](r432/REPLAY.md#actual-bands-orders-and-fields)
show which count first distinguishes the two explanations.

## What separate edge bounds can lose

For an ordinary opposite pair of magnitude x, an unresolved
positive step and a negative answer on the other side require
m < x ≤ p. Reversing which side resolves requires p < m.
**One fixed band cannot give both pairs of answers**, even
if the magnitudes differ between pairs. Separate checks can
miss this contradiction.

Even after fitting the pairs together, keeping only the range
of each edge can add a [spurious verdict](r432/REPLAY.md#what-separate-bounds-lose).
For example B, one mixed pair can force m < p. Then every
feasible band leaves a match if no counts were saved. The
individual ranges also admit m = 0.20, p = 0.05 µm, where
the starts and movements alone would suffice.

There is a useful exception. **After joint calibration**, the two
tight ranges with their correct open and closed ends preserve
the least choice sufficient across all remaining bands. For
an unresolved target we can take the larger distance on each
side from two possible bands and still fit every calibration pair.
For a resolved target only one distance matters. As a result,
[one actual band](r432/REPLAY.md#one-band-attains-the-union)
can realize the entire list of possible matches for each of
the four choices at once. Each match may use its own drawings
and true offsets. This result holds for one fixed target.

A finite history alone also [cannot prove that an edge is exactly
at zero](r432/REPLAY.md#why-zero-is-different). Every resolved
step has some strictly positive clearance. In either Narrow
example, an unresolved reading of zero with any positive error
radius can therefore leave all four counts ambiguous. With
zero error the starts and movements already suffice.

## What is hardest to do in water?

**Producing the flow.** Compare gap, tilt, circulation and core
profiles across launches at a common age. Can those repeat
together? At 9 mm the [modeled](OVERVIEW.md) slowing is
8.28 mm²/s while the enclosed area still grows at 0.50 mm²/s.
A measurement of slowing alone would leave the question of
shrinkage open. This comparison adds no launch data.

**Measuring it.** Verify the actual displacements on both sides
of an independently checked zero through the filled tank.
Record both endpoints and the raw positions, directions and
readings, including repeat approaches to the edges and the
wrap. Equal commands alone cannot establish equal magnitudes.
The opposite strict orders above would reject the joint
assumptions. Check the steps, zero and error bounds before
attributing a conflict to approach or drift. Repeat over time
and check horizontal alignment and independent redrawing
separately. These examples supply no measured accuracy,
probability or equipment tolerance.

[Exact conditions and examples](r432/REPLAY.md#exact-conditions) ·
[Tables](r432/REPLAY.md#reading-the-tables) ·
[Independent checks](r432/REPLAY.md#independent-checks) ·
[Clean replay](r432/REPLAY.md#clean-replay)
