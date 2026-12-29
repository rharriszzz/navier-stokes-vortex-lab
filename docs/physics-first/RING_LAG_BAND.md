# What if the direction is unresolved near zero?

**Scientific R429 · Request R441 · 28 December 2026**

**In both Narrow examples, even four reference counts can fail if
the unresolved band and the reading error are both positive.**
They can be as small as we like. Two true offsets on opposite
sides of zero can both give the answer “unresolved” and a reading
of zero. All the saved positions and both signed changes in
circulation can agree as well.

This changes the advice for choosing counts **before** seeing
either answer. With a [reliable sign](RING_LAG_JOINT.md), four
counts suffice in A through an error of 0.025 µm, and two suffice
in B at any error. With an unresolved band of positive width,
those guarantees survive only at exactly zero reading error.

![A table shows which counts suffice in the two Narrow examples. Any positive band leaves only the exact reading column protected. Below, the offsets −0.0005 and +0.0005 µm both lie on the included edges and share a reading of zero.](r429/lag_band.png)

## What can look the same?

On each of ten modeled 9 mm maps, two drawings of the same
outlines give two estimates of how much a partner slows a ring’s
initial spreading. An accurate pair gives two estimates within
1% of the modeled slowing. In an incompatible pair, no single
slowing fits both estimates to 1%, even with the numerical
allowances. A **match** here means an accurate pair and an
incompatible pair on one map could leave the same record.
A guarantee excludes all such matches in the selection.

Keep two starting heights and four signed movements on a stationary
0.8 µm grid. On each side we can also count the grid steps in
the two 1 µm gaps below and above a reference center. Both centers
are at −s relative to their local zeros. Each explanation uses
one shift s in the same allowed interval. The choices are no
counts, lower facing, lower facing with upper far, or all four.

Adding both signed changes in circulation leaves three candidate
comparisons, one on each Narrow map at averaging widths 0, 0.1875
and 0.5 mm. All three compare drawings **15 → 23** with **0 → 23**.
The [two examples](r429/REPLAY.md#worked-narrow-records) use
different shift intervals and different bounds on the true offset.

| Example | Allowed s in µm | Bound ν in µm | Least counts with an exact reading |
|---|---|---:|---|
| A | [−0.35, −0.25] | 0.25 | Four |
| B | [−0.001, 0.001] | 0.20 | Two, lower facing and upper far |

The true offset λ is the far vertical grid phase minus the facing
phase, wrapped into [−0.4, 0.4) µm. Both raw half steps give −0.4.
Require its magnitude to be at most ν. The direction report is
negative below −τ, positive above τ and **unresolved at both edges
and everywhere between them**. The separate reading can have
circular error up to η. The same two offsets must explain both
observations. The reading can disagree in sign or exceed ν.

## How two offsets hide inside the band

Take τ = η = 0.0005 µm. Here is one [record](r429/worked.csv)
for both examples. All lengths in the table are in µm.

| Drawings | Facing phase | Far phase | True offset | Shift in A | Shift in B |
|---|---:|---:|---:|---:|---:|
| Incompatible, 15 → 23 | 0.19975 | 0.20025 | +0.0005 | −0.30 | +0.0005 |
| Accurate, 0 → 23 | 0.40025 | 0.39975 | −0.0005 | −0.30 | −0.0005 |

Both explanations start at (−1, 0) and record movements
(0, 2, 0, −2) in grid steps. In A both save (1, 1, 1, 1).
In B both save (2, 1, 2, 1). Both give **unresolved, reading 0**.
The same horizontal alignment works for both. The [common
circulation changes](r429/circulation.csv) still fit.

Replace 0.0005 in this construction by any smaller positive ε.
The phases stay ε/2 to either side of 0.2 or 0.4. The offsets
become ±ε. The same records still agree. For any positive τ
and η we can choose ε small enough to fit both. At η = 0 the
two offsets would have to be identical. At τ = 0 their directions
would have to agree. The distinction at zero is exact.

## Can a wider band ever help?

**For a choice made in advance on these maps, no.** Every order
that could match still has a way to match as τ grows. With positive
τ and η, the least counts and the largest number of matches using
distinct drawing pairs are exactly what we get from [knowing only
the bound](r429/REPLAY.md#all-ten-maps). This holds on each map
and overall, for either horizontal alignment and either measurement.
Some individual comparisons can still be ruled out.

A particular pair of offsets behaves differently. At −0.1495
and −0.2005 µm, both initially report negative. At τ = 0.1495
only the first is unresolved. At τ = 0.2005 both are unresolved.
While these two answers disagree, other offsets can still make
the same drawing comparison match. This distinction matters when
using the result. A guarantee for every report is stronger than
a conclusion about **one report already in hand**.

## What is hardest to do in water?

**Producing the flow.** At 9 mm the modeled partner slows initial
spreading while the area still grows. Repeating the launch with
the same gap, tilt, circulation and core profiles at the same
age remains the production question. This calculation reuses
the same maps and adds no launch evidence.

**Measuring it.** Move a reference through known displacements
in the filled tank. Approach zero, both edges of the unresolved
band and the half-step wrap from both directions. Keep the raw
positions, both calibration endpoints, the direction answer and
the numerical reading together. A repeatable middle answer has
different consequences from a displaced zero or a biased reading.
Check changes over time, horizontal alignment and independent
redrawing separately. The calculation supplies no measured
accuracy, error probability or equipment tolerance.

[Reader](r429/REPLAY.md#reader) · [Exact conditions](r429/REPLAY.md#exact-conditions) · [Independent proof](r429/REPLAY.md#independent-proof-over-the-continuum) · [Evidence](r429/REPLAY.md#controls-and-certificates) · [Next task](../../SESSION_HANDOFF.md#next-task)
