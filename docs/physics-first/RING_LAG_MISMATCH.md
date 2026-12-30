# How closely must opposite calibration steps agree?

**Scientific R433 · Request R446 · 30 December 2026 UTC**

**For the two original Narrow records, any positive allowance
for unequal steps removes the guarantee.** In A, two saved
counts were enough to rule out a match. Now even four can
agree. In B, the requirement rises from one count to four.

Other calibration readings can protect **the same target
records** over a positive range. The endpoint matters. One
pair of examples works through 0.02 µm of mismatch, including
equality. Another works below 0.04 µm and loses the guarantee
at exactly 0.04 µm.

These are implications of different calibration records. We
have no measurement of how well real displacements agree.

![For both examples the original readings protect the smaller count choice only at zero mismatch. Narrower readings protect it through 0.02 µm and isolated contacts protect it strictly below 0.04 µm. For a separate A history the steps first fit at 0.01, the target above 0.0295 and all four counts can match above 0.08 µm.](r433/lag_mismatch.png)

## What a match means

Two tracings of a vortex ring give two estimates of how much
its partner slows the initial spreading. In an accurate pair
both estimates are within 1% of the modeled slowing. In an
incompatible pair no single value fits both to 1%, even with
the numerical allowances. Could one pair of each kind leave
the same saved record on the same modeled 9 mm map?

Keep the starting heights and four signed movements on a
stationary grid with marks 0.8 µm apart. The additional
counts describe the 1 µm reference gaps below and above
the center on each side. In order of cost, save none, the
lower facing count, that count plus the upper far count, or
all four. A separation rules out this particular ambiguity.
It cannot certify accuracy or recover unsaved fields.

The examples here also require agreement on **both signed
changes in circulation**. The three remaining candidates on
Narrow have IDs 13285, 16435 and 19375. Their averaging widths
are 0, 0.1875 and 0.5 mm. The [reader](r433/REPLAY.md#reader)
also checks positions alone, known or hidden horizontal alignment,
individual maps, orders and the separate comparison where the
original drawing is identified.

## How the calibration changes the answer

Use µm throughout. The offset between the far and facing grid
phases repeats every 0.8. Use the range from −0.4 up to but
excluding +0.4. Either half step lands at −0.4. Between −m and
+p, including the endpoints, the direction is unresolved.
Outside that band it is negative or positive. Keep one fixed
band and a separately checked zero for every observation.
Each explanation puts both reference centers at −s for an
allowed shift s. The two explanations can use different shifts.

Each calibration pair takes opposite steps. Both magnitudes
must lie in its stated bracket. Each must fit its own direction
and reading, including the allowed circular error. Let **κ**
bound the absolute difference between the magnitudes within
every pair. At zero they must agree. At 0.4 the condition
adds nothing to their individual limits. These recover the
[two earlier cases](RING_LAG_STEPS.md).

### A · A negative target

Use a shift s from −0.35 to −0.25 and a true offset of
magnitude at most 0.25. The target reads −0.175 ± 0.0255.
The [decisive distance](r433/REPLAY.md#negative-target-a)
is m = 0.15. Below it even four counts can match.

One unresolved calibration pair allows a forward magnitude
from 0.15 to 0.20 and a backward magnitude from 0.10 to 0.20.
A second pair resolves both signs at exactly 0.20. With equal
steps this puts m between 0.15 and 0.20, excluding 0.20. Two
counts suffice.

With κ = 0.001 the first pair could instead use **0.150 and
0.149**. The band m = 0.149, p = 0.150 fits both pairs.
That small change admits a match with all four counts.
The construction works with arbitrarily small positive slack.

### B · An unresolved target

Use a shift s from −0.001 to +0.001. The target reads
+0.35 ± 0.25 with true offset magnitude at most 0.20.
The reading wraps around. It leaves the positive interval
[0.10,0.20] and [one negative point](r433/REPLAY.md#unresolved-target-b),
−0.20. The latter becomes possible at m = 0.20 itself.

An unresolved pair at exactly 0.10 puts both edges at least
that far from zero. In a second pair both directions resolve.
Its forward reading allows 0.15 to 0.20 and the backward
reading allows 0.15 to 0.25. Equal steps force m strictly
below 0.20. Only positive offsets remain and one count suffices.

At κ = 0.001 the second pair could use **0.200 and 0.201**.
With m = 0.20, p = 0.10 both signs still resolve for that
pair. The negative point joins the positive offsets for the
target. Four counts are now needed.

### When equality changes the conclusion

Tighten the forward reading so the smallest possible step
in A is 0.17 or the largest in B is 0.18. At κ = 0.02 the
backward step in A still has to be at least 0.15. In B it can
be at most 0.20 and has to exceed m. Both original count
choices therefore work **at** the boundary.

In another calibration the backward reading wraps around.
It permits an isolated magnitude of 0.13 in A or 0.22 in B.
Those points first become reachable at κ = 0.04. Each is
enough to undo the corresponding guarantee immediately.
See the [readings and witnesses](r433/REPLAY.md#isolated-contacts).

## Check the observations before judging the record

The lower chart uses a different calibration for A. A bound
below 0.01 contradicts the steps themselves. From 0.01
through 0.0295 the steps can fit, but the target
cannot. Above 0.0295 and through 0.08 two counts suffice.
Above 0.08 even four can match. A missing signed link is a
separate lack of evidence. Only a possible record with eligible
comparisons can establish a separation.

[Joint calibration](r433/REPLAY.md#exact-edge-conditions) matters.
Two mixed directions can require m−p < κ and p−m < κ.
At zero those requirements contradict each other. At every
positive bound equal edges can satisfy both. Other observations
can force a positive threshold jointly, even when no single
pair requires that much slack.

One useful shortcut survives. **For one target** a single
actual band can still realize all four lists of possible
matches together. Each match can use its own explanations.
After fitting the whole history, the two tight edge ranges,
including their endpoint flags, preserve the least choice
sufficient throughout. They can add [spurious answers at
individual bands](r433/REPLAY.md#what-tight-ranges-preserve).
Keep the joint conditions for that question.

## What is hardest to do in water?

**Producing the flow.** Can gap, tilt, circulation and core
profiles repeat together across launches at a common age?
At 9 mm the [modeled](OVERVIEW.md) slowing is 8.28 mm²/s
while the enclosed area still grows at 0.50 mm²/s. Slowing
alone leaves the question of shrinkage open. This comparison
adds no launch data.

**Measuring it.** Check a zero through the filled tank. Save
both raw endpoint positions, the zero positions, approach
directions, readings and times for each pair. With forward
endpoint r₊, common zero r₀ and backward endpoint r₋ on the
same physical scale, the difference in magnitudes is

    |(r₊ − r₀) − (r₀ − r₋)| = |r₊ + r₋ − 2r₀|.

An error in that zero can enter twice. The [error bound](r433/REPLAY.md#what-is-hardest-to-do-in-water)
shows what independent position checks would have to establish.
In the narrower-reading examples, a verified upper bound
of 0.02 µm would suffice. For the isolated contacts, an
upper bound of 0.04 µm would leave a match possible with the
smaller count choice. A loose bound alone cannot tell us
how far the reference moved.
Equal commands or equal wrapped readings cannot settle it.
Repeat from both approaches and over time. Check zero, drift,
horizontal alignment and independent redrawing separately.
These modeled thresholds give no measured accuracy, probability
or equipment tolerance.

[Proof and examples](r433/REPLAY.md) ·
[Tables](r433/REPLAY.md#reading-the-tables) ·
[Independent checks](r433/REPLAY.md#independent-checks) ·
[Clean replay](r433/REPLAY.md#clean-replay)
