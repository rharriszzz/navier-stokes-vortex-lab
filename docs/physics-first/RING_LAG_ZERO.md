# Can one checked zero change what we need to save?

**Scientific R434 · Request R447 · 30 December 2026 UTC**

**Yes. One shared zero can make one saved count sufficient
where separate zeros would require four.** The difference
comes from keeping the positions of both endpoints of each
calibration step on the same scale. Even the exact range of
each edge of the direction band can lose that information.

There is a second consequence. In another modeled record,
**26 comparisons can match somewhere, but at most 20 can
match at one setting**. The first six require a zero below
0.01 µm. The last ten require a zero above it.

![For Narrow B a shared zero requires m plus p strictly below 0.30 µm. The corner at 0.20 and 0.10 is excluded. In a separate four-count record, six comparisons need z below 0.01 µm, ten need z above 0.01 µm and ten can occur on either side.](r434/lag_zero.png)

## What are we trying to distinguish?

On a modeled 9 mm map, two tracings of a vortex ring give
two estimates of how much its partner slows the initial
spreading. An accurate pair has both estimates within 1% of
the modeled slowing. In an incompatible pair no one value
fits both within 1%, even with the numerical allowances.
Could the two pairs leave the same record on the same map?

Keep both starting heights and four signed movements on
the 0.8 µm grid. The extra counts describe the spacings
between three reference marks on each side. The choices
are no counts, lower facing alone, lower facing with upper
far, or all four. A choice suffices if it rules out every
eligible match throughout the settings consistent with the
observations. An audit can tell us which fields would help.
It cannot recover a field we left out.

The offset between the two vertical grids has a reading
and a direction. Call it unresolved from −m through p,
including the edges. The two explanations must each fit
the same report. They can have different true offsets.

## Why the corner matters

Use [Narrow B](r434/REPLAY.md#one-count-or-four) with both
signed changes in circulation. The unresolved reading
+0.35 ± 0.25 µm, with true magnitude at most 0.20 µm,
allows positive offsets from 0.10 to 0.20 and one negative
point at −0.20. That point enters through the wrap. A match
with the lower facing count saved needs **both** sides,
so m must reach 0.20 and p must reach 0.10.

Now make two pairs of equal and opposite steps from one
physical zero. Its coordinate z on the position scale can
lie anywhere from −0.02 to +0.02 µm. In the first pair the
forward endpoint is at +0.11 and the direction resolves.
In the second pair the backward endpoint is at −0.19 and
its direction resolves. Those two observations alone require

    p < 0.11 − z       and       m < 0.19 + z.

Add them. **The zero cancels and m + p must be below 0.30.**
The corner needed for a match sums to exactly 0.30. Each
edge can reach its own threshold at some setting, but the
two cannot do so together. One count is enough. This
argument even survives [allowing unequal steps](r434/REPLAY.md#one-count-or-four).

If the two pairs can have different zeros, the corner
becomes possible as soon as the zero uncertainty exceeds
0.01 µm. One count and two counts can then match. All four
separate. Keeping just the two edge ranges makes the same
change. Closing their open ends can even change the answer
at exactly 0.01 µm.

Try the [reader](r434/REPLAY.md#reader) from the repository root.

    python -BS -m physics_first.ring_lag_zero_query --scenario B-shared --measurement combined --counts lower --rho .02 --compare --limit 0

## When the possible matches cannot coexist

In the [second record](r434/REPLAY.md#twenty-out-of-twenty-six)
keep positions alone with hidden horizontal alignment and all
four counts. The same zero must fit every calibration pair.
A setting fixes that zero and the two edges. Each comparison
can still use its own two explanations.

| Matching orders by geometry | Zeros that permit them, in µm | Number |
|---|---|---:|
| 177 | −0.015 < z < 0.01 | 6 |
| 481 | −0.015 < z ≤ 0.02 | 10 |
| 1577 | 0.01 < z ≤ 0.02 | 10 |

At z = 0 one setting gives 16. At z = 0.0175 another
gives 20. At exactly 0.01 only the middle group can occur.
No setting gives all 26, even though the comparisons share
no tracing pairs. Giving each calibration pair its own zero
can admit all 26. Knowing the horizontal alignment leaves
only the first six. Keeping both signed changes instead
rules out all the four-count matches here.

    python -BS -m physics_first.ring_lag_zero_query --scenario four-counts --counts all --rho .02 --support --limit 0

## Both earlier Narrow records

Keep the [original readings](RING_LAG_MISMATCH.md) and
allow up to 0.06 µm difference between the opposite steps.
Add [raw positions](r434/REPLAY.md#both-original-records)
and a second pair constraining the zero to within 0.02 µm.
With both signed changes, two counts suffice in A and one
in B. Widen **that second check** to 0.03 µm and allow a
zero farther than 0.02 µm. Now even four counts can agree
in A and four are needed in B. Which endpoint is included
matters. In two other histories [one isolated zero](r434/REPLAY.md#isolated-contacts)
at a distance of 0.04 µm changes the answer at equality.

Check the history first. Then check whether the target can
occur at all. An impossible history, an impossible target or
a missing signed link cannot establish separation.

## What is hardest to do in water?

**Producing the flow.** Can gap, tilt, circulation and core
profiles repeat together at a common age across launches?
At 9 mm the partner [slows the modeled spreading](OVERVIEW.md)
by 8.28 mm²/s while the enclosed area still grows by
0.50 mm²/s. This calculation adds no launch evidence.

**Measuring it.** Does one physical zero hold through the
filled tank over all the steps? Save the raw positions of
both endpoints, every zero check, times, approach directions
and readings. A common zero can constrain two edge distances
together. Assuming one when it moved can make too few
counts look sufficient. Check drift and approach separately,
along with horizontal alignment and independent redrawing.
The [position check](r434/REPLAY.md#what-is-hardest-to-do-in-water)
describes what would support or undermine this assumption.
The examples establish no measured accuracy, probability
or equipment tolerance.

[Exact comparison](r434/REPLAY.md) ·
[Which shortcuts survive](r434/REPLAY.md#which-shortcuts-survive) ·
[Tables](r434/REPLAY.md#reading-the-tables) ·
[Independent checks](r434/REPLAY.md#independent-checks) ·
[Clean replay](r434/REPLAY.md#clean-replay)
