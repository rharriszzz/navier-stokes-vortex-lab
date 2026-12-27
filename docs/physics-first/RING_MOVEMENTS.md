# Does keeping both outline movements help?

**Scientific R403 · Request R417 · 26 December 2026**

**Yes. Keeping both movements raises the first ambiguous match from
⅓ to ½ µm of allowed spacing error** when the changes in circulation
on both sides must also agree. At that new bound each saved position
can be off by **¼ µm**. The first match shifts from the Narrow maps
to the Wide maps. This gain requires a common position reference.

We want to measure how much one vortex ring slows the spread of the
other. Two people trace the same image of the flow. Each draws an
outline on the side facing the partner and another on the far side.
A movement here is the **difference between tracings** along the
direction of flight. It describes a change in the drawing on one
image, with no elapsed time.

In some pairs the two estimates of slowing cannot both be within 1%
of any common value. Can a warning distinguish those *incompatible*
pairs from pairs in which both estimates are within 1% of the modeled
slowing? One match between the groups defeats any warning that sees
only the matching readings. We keep the same [ten modeled maps](r403/PLAN.md)
of a 9 mm release and change what we retain from each drawing.

![On Narrow the possible differences touch the diagonal at 0.533 µm on both axes and miss zero. With both movements kept, Wide gives the first ambiguity at a spacing allowance of 0.500 µm.](r403/movements.png)

## Two differences that disappear on subtraction

[Previously](RING_REUSE.md) we kept the change in spacing. Subtract
the far movement from the facing movement to get this number. The
same amount added to both vanishes. Here are the reported movements
for the earlier first match on Narrow. Keep its original recording
errors, each at most ⅙ µm in magnitude.

| Pair of tracings | Facing movement | Far movement | Change in spacing |
|---|---:|---:|---:|
| 17 → 21, incompatible | +1.565 µm | −0.667 µm | +2.232 µm |
| 0 → 23, both accurate | +1.033 µm | −1.199 µm | +2.232 µm |
| First row minus second | **+0.533 µm** | **+0.533 µm** | **0** |

Each entry is rounded separately. The equal differences are exactly
√3/2 − 1/3 µm. In the figure, the dashed line means the two changes
in spacing agree. Keeping both movements requires reaching the origin.
The blue rectangle shows every possible result for these records at
that allowance. It touches the line at one corner and misses the origin.

The two facing outlines both end at the upper position, so the error
there cancels. The two starts differ by √3/2 µm. For this particular
match to survive, the two starting errors must together cover that
distance. This needs **h = √3/2 ≈ 0.8660 µm**, where h is twice the
maximum error in a saved coordinate. A [different comparison on Narrow](r403/REPLAY.md#two-comparisons-on-narrow)
matches sooner at h ≈ 0.6160 µm.

## Why Wide now comes first

On Wide, compare 13 → 17 with 23 → 12. We read the accurate pair
in reverse order, flipping the signs of all four changes together.
Both far outlines go **down to right**. Their movements agree for
every recording error because each saved position keeps its error
on reuse. Only the facing side can separate the records.

| Tracings on Wide, point readings | Estimated slowing in mm²/s | True facing movement | Recorded facing movement |
|---|---:|---:|---:|
| 13 → 17, incompatible | 8.298 → 8.121 | −1.366 µm | −0.866 µm |
| 23 → 12, both accurate | 8.321 → 8.211 | −0.366 µm | −0.866 µm |

One facing outline starts at the right position and the other ends
there. Save it ¼ µm lower along flight. Save down and up ¼ µm higher.
This adds ½ µm to the first movement and subtracts ½ µm from the
second. These three errors close the 1 µm gap. Any smaller allowance
falls short. With the far errors zero, both records report +1.366 µm
on that side. The two signed changes in circulation can simultaneously
agree at about −308.868 and −704.674 µm²/s under the [shared numerical
allowance](RING_ALLOWANCE.md). The [estimates of slowing](r387/assignments.csv)
stay fixed.

Across the ten maps, 377 comparisons can match both circulation
changes. The facing side sets the bound for 43 of them. Its smallest
bound is **½ µm**. The far side sets it for the other 334, with
smallest bound **(2√3 − 1)/4 ≈ 0.6160 µm**. This rules out an earlier
match anywhere. Keeping both movements raises the bound in **200 of
377** comparisons and leaves 177 unchanged. Neither Upper map admits
a circulation match at any h.

[Exact Wide example](r403/REPLAY.md#wide-in-reverse-order) · [Bounds by side](r403/support.csv) · [All first matches](r403/contacts.csv)

## What if we know the original?

Now compare a tracing that misses the 1% target with one that meets it.
Start each record at the known original. Keep its spacing exact and
allow its two coordinates the same unknown recording error. With
circulation included, the first bound rises from **¼ to √3/2 µm**.
Tracing 16 can match 1 on each Narrow map. On each Wide map 2 can
match 22 and 4 can match 24. These nine matches can all hold at once.

The table gives the earliest bound across maps for each question.
“Together” requires one assignment of errors and numerical terms
per map. “Disjoint” also forbids reusing a record, meaning a pair of
tracings or one comparison with the original.

| Reference | Require circulation too? | Earlier h in µm | New h in µm | Individual | Together | Disjoint together |
|---|---|---:|---:|---:|---:|---:|
| Pairs | No | 0.2500 | 0.2500 | 10 | 10 | 10 |
| Pairs | Yes | 0.3333 | 0.5000 | 3 | 3 | 3 |
| Known original | No | 0.1830 | 0.3660 | 58 | 58 | 20 |
| Known original | Yes | 0.2500 | 0.8660 | 9 | 9 | 9 |

At the **same h**, any match of both movements also matches spacing.
The 58 matches above occur at twice the earlier bound. They all use
just two misses per map. Each can match more than one accurate record.
This explains the [limit of 20 disjoint matches](r403/REPLAY.md#the-known-original).
With circulation required and each map taken at **its own** first
bound, there are 10 disjoint matches between pairs and 16 with a
known original. These sums combine different error allowances.

[Ten maps](r403/summary.csv) · [Totals](r403/totals.csv) · [Assignments and upper bounds](r403/bounds.csv)

## What is hardest to do in water?

**Producing the flow.** Can we repeat the launch closely enough to
compare the rings at a common age? Check the gap, tilt, circulation
and core profiles across launches. The modeled area [still grows](RING_SENSITIVITY.md)
at 9 mm. Changing the record of a drawing tells us nothing new about
reproducing that launch.

**Measuring the slowing.** Can we register both outlines to the same
frame each time? Save the positions and their identities with the
velocity map. First record fixed outlines again, then independently
redraw the same image. A redraw can also change the flow sampled by
each outline. A shift of the reference between tracings can move both
reported positions together. That is precisely the information that
helped us separate the Narrow example.

Only five positions per side enter this comparison. The 1,831 other
pairs and two unresolved original readings stay outside the groups.
Registration, shape changes, calibration, sampling, timing, wall
optics, noise, tracer slip, launch variation and duration remain open.
These bounds give neither a camera tolerance nor a failure rate in water.

[Plan](r403/PLAN.md) · [Proof and replay](r403/REPLAY.md) · [Checks](r403/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
