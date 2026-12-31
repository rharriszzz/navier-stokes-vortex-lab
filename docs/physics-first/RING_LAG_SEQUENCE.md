# How far can the zero move between checks?

**Scientific R435 · Request R448, resumed in R449 · 31 December 2026 UTC**

**The order of five calibration checks can decide whether
one reference count is enough or all four are needed.**
A count records the spacing between two reference marks in
grid steps. The question is how many of those spacings we
need to save to tell two pairs of ring tracings apart.

Keep the same five observations, including two exact checks
of the physical zero at the beginning and end. This zero is
the point from which we measure two opposite calibration
steps. Suppose it can move by at most 0.015 µm between
consecutive checks.

* Put the informative test second or fourth. Its zero can be
  at most 0.015 µm from the reference. One count suffices.
* Put it third. The zero can reach 0.030 µm and get back in
  time. Now one or two counts can agree in a misleading
  comparison. All four separate the pairs.

This is a [modeled Narrow B record](r435/REPLAY.md#five-checks-in-two-orders)
with positions and both signed changes in circulation. The
critical position is **strictly above 0.020 µm**. Equality
still leaves one count sufficient. Reversing the whole history
preserves the answer. Moving one check within it can change it.

![Two orders of five calibration checks. The highest possible zero at each check is 0, 0.015, 0.030, 0.015 and 0 µm. At the second check one count suffices. At the third four are needed. Six examples below show exactly where the decision changes.](r435/lag_sequence.png)

## What would the extra counts tell us?

On one modeled 9 mm velocity map, two tracings of a ring
give two estimates of how much its partner slows the initial
spreading. An accurate pair puts both estimates within 1% of
the modeled value. In an incompatible pair no one value fits
both that closely, even with the numerical allowances. Could
those two pairs leave the same saved record?

Keep both starting heights and four signed movements on a
0.8 µm grid. The extra counts give the spacings between three
reference marks on each side of the ring. Save none, the lower
facing count, that count with upper far, or all four. A choice
suffices if **every** setting consistent with the record rules
out a match. Only fields actually saved can settle the question.

The offset between the two vertical grids has a direction and
a circular reading. The direction is unresolved for offsets
from −m through p, including both edges. A fixed band [−m,p]
must fit the entire experiment. Each pair of opposite calibration
steps uses a common physical zero on a separate position scale.
Call its coordinate at check i **zᵢ**. Keep the direction and
grid references fixed as zᵢ varies.

## Why one extra transition matters

In the five-check example the informative pair has raw
endpoints +0.18 and −0.18 µm. The backward step resolves,
so its magnitude 0.18 + zᵢ must exceed m. A misleading match
with one or two counts in [Narrow B](r435/REPLAY.md#the-narrow-b-corner)
needs m at least 0.20. That is why zᵢ has to exceed 0.02.

Let Δ be the largest change allowed **per transition**.
A check one transition from a known zero can move by Δ.
A check two transitions away can move by 2Δ if the return
trip and the other readings allow it. With the two exact
end checks, one count therefore works through Δ = 0.02
for the near test and through Δ = 0.01 for the middle one.
If both end checks themselves allow ±0.01, the middle limit
falls to 0.005. All lengths here are in µm.

The [original Narrow A reading](r435/REPLAY.md#both-original-records)
has the opposite sign. It needs zᵢ below −0.02 to create the
extra match. The same change in order takes it from two counts
sufficing to **even four counts agreeing**.

Try the [reader](r435/REPLAY.md#reader) at the repository root.
Compare the same observation at checks 2 and 3.

    python -BS -m physics_first.ring_lag_sequence_query --scenario B-near --measurement combined --counts lower --delta .015 --support --limit 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-middle --measurement combined --counts lower --delta .015 --support --limit 0

## Sometimes there is no positive margin

In the [two-check example](RING_LAG_ZERO.md), let each zero
be within 0.02 µm of the reference. The directions require

    p < 0.11 − z₁        m < 0.19 + z₂.

The problematic match needs p ≥ 0.10 and m ≥ 0.20 together.
It needs **z₁ < 0.01 < z₂**. A shared zero rules it out. Any
positive Δ allows zeros just far enough apart to straddle
0.01. The least choice jumps from one count to four, even
if opposite steps always have equal magnitudes.

Change the first forward endpoint to +0.10 and its opposite
interval to [−0.14,−0.06] µm. Now the match requires z₁ < 0
and z₂ > 0.01. One count survives through Δ = 0.01.
In [other records](r435/REPLAY.md#isolated-and-strict-contacts)
a change of decision can occur at equality, or one count
can suffice at just **one** value of Δ. First check that
the history and the target are possible. Missing information
about circulation is a separate outcome.

## How many could match at once?

In [another record](r435/REPLAY.md#twenty-or-twenty-six)
keep positions alone, hidden horizontal alignment and all
four counts. There are 26 disjoint comparisons that can
match somewhere. Six need the second zero below 0.01 µm.
Ten need the first above 0.01 µm. The remaining ten can
occur with either group.

| Allowed change | Possible across settings | Most at one band and one sequence |
|---|---:|---:|
| Zero | 26 | 20 |
| Any positive value through 0.04 µm | 26 | 26 |

At Δ = 0 all checks share a zero, so the two groups cannot
coexist. With any positive allowance the first zero can be
just above 0.01 and the second just below. The list of
possibilities stays the same. Even exact ranges for m and p
taken separately can lose this distinction.

## What is hardest to do in water?

**Producing the flow.** Can a launch repeat the gap, tilt,
circulation and core profiles together at a common age?
At 9 mm the partner [slows the modeled spreading](OVERVIEW.md)
by 8.28 mm²/s while the enclosed area still grows by
0.50 mm²/s. The calibration calculation adds no evidence
about launch repeatability.

**Measuring it.** Could independent, timed zero checks
through the filled tank support the claimed change limit?
A return to the same reading at the end can hide motion
in between. Keep both raw endpoints of each pair, the
zero checks and their uncertainties, times, order,
directions and readings. Check approach effects and drift
separately from horizontal alignment and independent
redrawing. A fit shows what could have happened. A
[bound on what did happen](r435/REPLAY.md#what-is-hardest-to-do-in-water)
needs independent evidence. These examples establish no
measured precision, probability or equipment tolerance.

[Exact comparison](r435/REPLAY.md) ·
[Attainment and edge ranges](r435/REPLAY.md#which-shortcuts-survive) ·
[Tables](r435/REPLAY.md#reading-the-tables) ·
[Independent checks](r435/REPLAY.md#independent-checks) ·
[Clean replay](r435/REPLAY.md#clean-replay)
