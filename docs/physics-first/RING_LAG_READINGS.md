# Which zero reading matters most?

**Scientific R436 · Request R451 · 31 December 2026 UTC**

**In a modeled five-check calibration, knowing the zero at
check 3 alone is enough.** Even perfect readings at checks
1, 2, 4 and 5 leave the crucial question open if we miss
check 3.

The difference matters when deciding how much information
to save from a tracing of a vortex ring. In the Narrow B
example below, save both signed changes in circulation as
well as the positions. Then **one reference count** suffices
if the middle reading puts the zero within 0.020 µm of the
reference. Without that reading we need **four**.

A second question is how much the physical zero could have
moved. We can answer that exactly. Even the best possible
bound on that motion loses information about **where** the
zero was at a particular check.

![Narrow B with readings of 0 ± 0.010 µm. A sequence fitting the readings changes by 0.020 µm. A second sequence changes by only 0.015 µm but exceeds the reading allowance at checks 2, 3 and 4. A lower chart shows which error allowances let one count suffice in two modeled records.](r436/lag_readings.png)

## What do we want to tell apart?

Two tracings on the same modeled velocity map give two
estimates of how much a partner ring slows the initial
spreading of a vortex core. An accurate pair puts both
estimates within 1% of the modeled value. In an incompatible
pair no single value fits both that closely, including the
numerical allowances. Could the two pairs leave identical
saved fields?

Keep the two starting heights and four signed movements
on a 0.8 µm grid. Each extra count gives the spacing in
grid steps between two reference marks. The four options
are no counts, lower facing, lower facing with upper far,
or all four. A choice suffices when it rules out a match
at **every** feasible setting. An unsaved count cannot
help us read an existing record.

The two sides of the ring have vertical grids with an
offset between them. A direction test calls offsets from
−m through p unresolved. One such band has to fit the
whole calibration and the record. Each calibration check
makes two opposite steps from one physical zero, measured
on a separate linear scale. A change in that zero leaves
the grid and direction references fixed.

## A fit and a guarantee

In [R435](RING_LAG_SEQUENCE.md) we supplied a limit on
the change between checks. Here the only information
about the zero, beyond the original bounds and calibration,
comes from independent readings at specified checks. We
let the error in each reading range up to a common allowance
ε. Missing readings leave the full original uncertainty.

In [Narrow B](r436/REPLAY.md#the-informative-check), the
first and last checks already fix the zero at 0. At the
third check the two endpoints are exactly +0.18 and −0.18 µm.
The backward step has magnitude 0.18 plus the zero position.
It must exceed m. An extra match would require m at least
0.20 µm, so this zero must be **strictly above +0.020 µm**.
Equality still protects the record.

Take five readings of 0 with ε = 0.010 µm.

* A stationary zero fits. Another fit goes from +0.010 to
  −0.010 µm on successive checks. The largest possible
  change is exactly 0.020 µm.
* Retain only this sharp change limit. The [second sequence
  in the figure](r436/REPLAY.md#follow-the-extra-match) moves
  by at most 0.015 µm per transition. It reaches +0.0275 µm
  at check 3 and allows a misleading match. It violates
  three of the original readings.

Across all ε, keeping the five readings protects one count
through **0.020 µm**. Keeping just the change limit protects
it only through **0.005 µm**. The same comparison in Narrow A
protects two counts up to those respective limits. Above
them even all four counts can agree. These are conditional
results for two records with both signed changes. The
[table for positions alone](r436/REPLAY.md#what-the-saved-fields-change)
gives different answers.

To see what check 3 contributes, run these two
[reader examples](r436/REPLAY.md#reader) from the repository
root in the [replay environment](r436/REPLAY.md#clean-replay).
Read the **least** column under **Keep the individual readings**.
The first has only the middle reading, with 0.010 µm
uncertainty. The second has exact readings everywhere
except the middle.

    python -BS -m physics_first.ring_lag_readings_query --scenario B-middle-only --measurement combined --counts lower --epsilon .01 --compare --limit 0
    python -BS -m physics_first.ring_lag_readings_query --scenario B-middle-missing --measurement combined --counts lower --epsilon 0 --compare --limit 0

## Two ways a bound can mislead

**The same band must work twice.** In [one example](r436/REPLAY.md#one-band-for-both-checks)
each zero position can range from −0.020 to +0.020 µm.
Taking opposite endpoints suggests 0.040 µm of movement.
The two checks require the same direction band. Together
they force a change strictly below 0.010 µm. Every smaller
nonnegative change is possible.

**Equality can decide the count.** In [a second example](r436/REPLAY.md#why-contact-matters)
the change can approach 0.040 µm. At ε = 0.020 µm it cannot
reach it. The misleading match needs that exact endpoint.
Keeping the strict inequality protects one count until
ε reaches 0.060 µm. Allowing equality prematurely would
require four counts already at 0.020 µm.

[Another record](r436/REPLAY.md#sixteen-twenty-or-twenty-six)
shows the difference between separate matches and matches
that can happen together. With positions alone, horizontal
alignment hidden and all four counts saved, two exact
readings of zero leave 16 disjoint matches. Discard their
locations and retain only zero change. Across all possible
common locations 26 matches remain, with at most 20 at
one setting. With readings of zero and ε just above 0.010 µm,
one sequence and one band can realize all 26.

## What is hardest to do in water?

**Producing the flow.** At a 9 mm gap the modeled partner
slows the initial spreading by about 8.28 mm²/s while
the enclosed area still grows by about 0.50 mm²/s.
[Compare the launches](OVERVIEW.md#how-far-are-we-from-doing-this-in-water)
at the same age. Check gap, tilt, circulation and core
profiles together. This calculation adds no evidence
about their repeatability.

**Measuring it.** Could a separate check through the
filled tank locate the same physical zero when each pair
of steps is made? Save each reading, uncertainty and time
with the two raw endpoints, their intervals, the directions
and circular readings. Preserve the order and separate
phase and direction references. Check both approaches,
drift, horizontal alignment and independent redrawing.
A return to the starting zero need not reveal what happened
at the informative check. Even perfect readings at the
checks leave motion between those instants unknown.

These are modeled limits. No tank accuracy, probability,
speed or equipment tolerance has been measured. A common
error shared by the zero readings is still an open question.

[Exact rules, examples and reader](r436/REPLAY.md) ·
[Tables](r436/REPLAY.md#reading-the-tables) ·
[Verification](r436/resources.txt) ·
[Next task](../../SESSION_HANDOFF.md#next-task)
