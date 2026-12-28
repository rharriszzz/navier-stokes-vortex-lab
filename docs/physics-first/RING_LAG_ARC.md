# How much error can the offset reading tolerate?

**Scientific R426 · Request R427 · 28 December 2026**

At **+0.300 µm**, an offset error up to and including **0.099 µm**
still lets two reference counts separate all three Narrow comparisons
that also agree on circulation. A larger error can leave all three
unresolved even with four counts. At **+0.201 or +0.399 µm**, the
same two counts work only for an exact reading. The margin is zero.

Those numbers apply to a 0.8 µm grid and a center shift between
−0.001 and +0.001 µm. There is a second way to lose separation.
**Two explanations can fit the same reading with different true
offsets.** Testing every possible exact offset in turn can miss
the match.

## Which records can look the same?

On each of ten modeled maps at a 9 mm ring gap, trace the two
rings twice. Each drawing gives an estimate of how much the
partner slows the initial spreading. An accurate pair puts both
estimates within 1% of the modeled slowing. An incompatible pair
cannot put both within 1% of any one slowing, even with the retained
numerical allowances. We ask whether these two kinds of pair can
produce the same record on the same map.

Save both starting heights and the four signed movements. Each
side has [reference gaps](RING_GAPS.md) of 1 µm below and above a
center. Save no step counts, the lower facing count, that count
and the upper far count, or all four. We check positions alone
and also require agreement on both signed changes in circulation.
With circulation, three comparisons remain candidates, one each
at Narrow averaging widths 0, 0.1875 and 0.5 mm.

The two centers sit at −s from their local zeros. Each explanation
chooses its own s in the same [calibrated interval](RING_INTERVALS.md).
The far vertical grid phase minus the facing phase is the true
offset λ. The instrument reports ℓ with error radius η. Allow
any λ whose shorter distance from ℓ is at most η on a circle of
circumference 0.8 µm. For example, +0.399 and −0.400 µm are
0.001 µm apart. Both raw half steps are recorded as −0.400 µm.

## The whole range matters

![Panel A shows three closed triangular regions where two counts separate the signed comparisons. The largest allowed radii are 0.100 at −0.100 and +0.100 and 0.099 at +0.300 µm. Panel B shows how different offsets can give matches when the center shift is fixed at −0.300 µm, even though no common offset can.](r426/lag_arc.png)

In panel A, two counts separate the signed comparisons exactly
when the **entire closed range** fits in one of these intervals,
in µm.

| Allowed offset interval | Reading with the most margin | Largest radius there |
|---|---:|---:|
| [−0.200, 0] | −0.100 | 0.100 |
| [0, +0.200] | +0.100 | 0.100 |
| [+0.201, +0.399] | +0.300 | 0.099 |

Inside an interval, take the distance to its nearer endpoint.
Equality still separates. Four counts give the same intervals.
A range can touch zero. If it crosses zero, the explanations
can use offsets of opposite signs. With ℓ = 0 and η = 0.001,
for example, +0.0005 and −0.0005 work together. Requiring a
[common true offset](RING_EXACT_LAG.md) misses all three matches
for every radius above zero through 0.200 µm.

The table gives the **fewest counts** for the same center interval.
“Fail” means four still allow a match. The first two results use
positions alone, with horizontal alignment hidden or known. The last
also uses circulation and works for either horizontal case.

| Reading ℓ (µm) | Radius η (µm) | Hidden | Known | With circulation |
|---:|---:|---:|---:|---:|
| −0.400 | 0 | Fail | Fail | Fail |
| −0.100 | 0.099 | 4 | 0 | 0 |
| −0.100 | 0.0991 | Fail | 2 | 1 |
| −0.001 | 0.001 | Fail | 0 | 0 |
| 0 | 0 | 0 | 0 | 0 |
| 0 | 0.001 | Fail | Fail | Fail |
| +0.001 | 0.001 | 2 | 2 | 2 |
| +0.050 | 0.049 | 2 | 1 | 1 |
| +0.201 | 0 | 2 | 2 | 2 |
| +0.201 | 0.001 | Fail | Fail | Fail |
| +0.300 | 0.099 | 2 | 2 | 2 |
| +0.300 | 0.0991 | Fail | Fail | Fail |
| +0.399 | 0 | 2 | 2 | 2 |
| +0.399 | 0.001 | Fail | Fail | Fail |

For instance, at −0.100 ± 0.0991 µm the range extends past
both −0.199 and −0.001. On positions alone, 20 comparisons
can still match with all four counts if horizontal alignment is
hidden. Knowing that alignment removes those 20. The
[minimum rules](r426/REPLAY.md#the-central-example) explain
why the lower facing count alone now suffices with circulation.

## A match entirely on one side of zero

In panel B, fix s at −0.300 µm. With all four counts, **no common
true offset anywhere on the circle** gives a signed match. Yet at
ℓ = −0.300 µm any positive radius admits one. For η = 0.001 µm
these are two explanations for the same readings on Narrow.

| Explanation | True offset (µm) | Starts | Movements | Four counts |
|---|---:|---|---|---|
| Incompatible pair | −0.2995 | −1, 0 | 0, 2, 0, −1 | 1, 1, 1, 2 |
| Accurate pair | −0.3005 | −1, 0 | 0, 2, 0, −1 | 1, 1, 1, 2 |

The [worked records](r426/REPLAY.md#worked-narrow-records) give
the phases and signed changes. The two true offsets can be made
as close together as desired. The effect also occurs at a
**positive threshold**. At +0.250 µm four counts work through
radius 0.050. At 0.051 µm, +0.3005 and +0.2500 work together.
Both are positive and the range stays clear of the wrap.

Across the seven geometries and four count choices, allowing
two offsets adds matches somewhere for **17 of 28** combinations.
The [reader](r426/REPLAY.md#reader) gives the full radius range
of each difference, with closed and open ends distinguished.
The separate question with an identified original still has
no position matches. A map with no signed comparison available
is labeled separately.

## What is hardest to do in water?

**Producing the flow.** I would first test whether repeated
launches reproduce gap, tilt, circulation and core profiles at
a common age. At 9 mm the partner can [slow spreading even as
area grows](RING_SENSITIVITY.md). Calibration cannot establish
that two launches started in comparable states.

**Measuring the slowing.** Move a reference by known amounts
through the filled tank on both sides of zero and the half-step
wrap. Keep the raw positions and both ends of the compatible
range. Does that range fit on one side of a separating boundary?
A rounded central reading can hide a crossing. Unwrap the endpoints
before estimating the span. Check drift, horizontal alignment and
independent redrawing separately.

These are ideal records with five positions per outline and a
stationary grid. They establish no experimental accuracy, error
probability or hardware tolerance. Optical distortion, noise,
timing and real contour errors remain open.

[Proof and reader](r426/REPLAY.md) · [Examples](r426/examples.csv) · [Least counts](r426/minimum.csv) · [Disjoint sets](r426/groups.csv) · [Checks](r426/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
