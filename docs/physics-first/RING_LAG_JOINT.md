# When does knowing the sign help?

**Scientific R428 · Request R437 · 28 December 2026**

**Save all four reference counts and record the sign separately**
if the center shift is between −0.35 and −0.25 µm and the true
offset has magnitude at most 0.25 µm. With both signed changes in
circulation, this separates the three remaining Narrow comparisons
for every offset reading with error at most **0.025 µm**. At the
limit itself it still works. A larger error can leave all three
comparisons ambiguous.

For a shift between −0.001 and +0.001 µm and a true offset of at
most 0.20 µm in magnitude, **two counts and the sign suffice**.
Save lower facing and upper far. In this case even a reading with
no useful precision leaves that guarantee intact.

![With signed circulation changes, a separate sign and four counts work through 0.025 µm of error in the first example. Two counts and sign work at every radius in the second. An open 0.05 µm gap explains the first threshold.](r428/lag_joint.png)

## What do the counts protect against?

On each of ten modeled 9 mm maps, two drawings of the same
outlines give two estimates of how much the partner slows the
initial spreading of a ring. An accurate pair puts both estimates
within 1% of the modeled slowing. For an incompatible pair, no
single slowing can do that even with the numerical allowances.
A **match** means that an incompatible pair and an accurate pair
could leave the same record. A guarantee excludes every such
match on the selected maps.

Keep both starting heights and all four signed movements on the
0.8 µm grid. On each side, count the grid steps in the 1 µm gap
below and the 1 µm gap above a reference center. The two centers
sit at −s relative to their local zeros. Each explanation may use
its own s in the reported interval. Adding the two signed changes
in circulation leaves three candidate comparisons, one on each
Narrow map with averaging width 0, 0.1875 or 0.5 mm.

The **offset** is the far vertical grid phase minus the facing
phase, wrapped into [−0.4, 0.4) µm. Either raw half step becomes
−0.4. Before observing it, we know a bound ν on its magnitude.
We choose which counts to save. We then get its true sign
(negative, zero or positive) and a reading with circular error at
most η. The reading itself may have the opposite sign or lie
outside the bound. A match now requires **one pair of true offsets**
that agrees on the sign, can give the same reading and fits all
the saved marks.

## Why the two measurements work together

In example A, [a reading of zero](RING_LAG_PLAN.md#a-reading-of-zero)
can cover two arbitrarily close offsets on opposite sides of zero.
Two other offsets, −0.10 and −0.23 µm, have the same sign and also
permit a match. Looking up which drawing comparisons pass each
test separately would therefore keep all three.

With four counts and a **common negative sign**, the closest
possibilities approach −0.200 µm from below and −0.150 µm from
above. The grid gives the next higher mark on ties. Neither open
edge can close the gap. With a common positive sign the limits
are +0.150 and +0.200 µm. A common zero is impossible. The
difference must exceed 0.050 µm, so a reading within 0.025 µm
of both offsets cannot exist.

Increase the radius to 0.0255 µm. The following [worked record](r428/worked.csv)
fits a common reading of **−0.175 µm**. Lengths are in µm.

| Drawing pair | Shift s | Facing phase | Far phase | True offset |
|---|---:|---:|---:|---:|
| Incompatible, 15 → 23 | −0.25025 | 0.199875 | 0.050375 | −0.1495 |
| Accurate, 0 → 23 | −0.30 | 0.40025 | 0.19975 | −0.2005 |

Both give starting heights (−1, 0), movements (0, 2, 0, −1) and
counts (1, 1, 1, 1) in grid steps. Both signed changes can agree.
Using just two counts admits a match even at the exact offset
−0.10 µm. In that case the count lists (1, 2, 2, 1) and
(1, 1, 1, 1) agree on the first and last entries.

## Why two counts work across zero

In example B the sign excludes all matches with two counts for
**every** radius from 0 through 0.4 µm. With only lower facing,
two explanations can have the very same offset +0.0005 µm and
give counts (2, 1, 2, 1) and (2, 1, 1, 2). The upper far count
distinguishes them. Even an exact offset cannot rescue a record
that omitted it.

A reading alone with any positive error can still cover offsets
of opposite signs. Loosening ν even slightly above 0.20 µm allows
a common exact offset and defeats all four counts. The guarantee
uses the independent bound as well as the recorded sign.

## Choosing counts for another interval

For positions **with both signed changes**, here is the complete
rule across the ten maps. Use µm, 0 ≤ ν, η ≤ 0.4 and a center
shift interval [a,b] inside [−0.4,0.4]. A single value means a
fixed shift. Stop at the first applicable row. Every interval in
this table includes both ends.

| Save | Condition for the sign and reading together |
|---|---|
| No counts | ν = 0 or the whole shift interval lies in [0,0.2] |
| Lower facing | The whole interval lies in [−0.2,0] |
| Add upper far | ν ≤ 0.2 and the whole interval lies in [−0.2,0.2] |
| All four | ν ≤ 0.2, or a = b = −0.4, or the whole interval lies in [0.2,0.4] |
| All four | The negative interval test below passes |
| Even four can match | None of the preceding rows applies |

For the negative interval test set **c = min(−b, 0.6+a)**.
Four counts work if **ν ≤ c and η ≤ (c−0.2)/2**. They also
work for an exact reading (η = 0) at any fixed shift strictly
between −0.4 and −0.2. In example A, c = 0.25. Extending either
end of its interval or increasing ν loses the guarantee even
with an exact reading.

For **positions alone**, horizontal alignment matters. With
known alignment the two example answers survive. With hidden
alignment even four counts leave matches in both examples.
The [complete rule](r428/REPLAY.md#the-least-number-of-counts)
covers both cases. Use the [reader](r428/REPLAY.md#reader)
for individual maps, drawing orders or either measurement alone.
It distinguishes a missing signed link from a successful separation.
In the separate comparison keeping the identified original first,
the movements already exclude all matches.

## What is hardest to do in water?

**Producing the flow.** Compare the gap, tilt, circulation and core
profiles of repeated launches at a common age. At a 9 mm gap a
partner can slow the growth of area while the area still increases.
No count choice establishes repeatability or actual contraction.

**Measuring it.** A sign inferred from the same uncertain number
can be wrong near zero and at the half-step wrap. A useful check
would move a reference by known displacements through the filled
tank, approaching each boundary from both directions. Establish
which signs can be certified independently of the reading and
where the direction remains unresolved. Keep the raw positions
and both calibration endpoints. Check drift, horizontal alignment
and independent redrawing separately.

The limits above describe these modeled records. Real optics,
tracer motion, shared errors, contour placement and duration of
the slowing signal remain open. The calculation establishes no
experimental accuracy, probability or equipment tolerance.

[Plan](r428/PLAN.md) · [Proof, tables and reader](r428/REPLAY.md) · [Checks](r428/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
