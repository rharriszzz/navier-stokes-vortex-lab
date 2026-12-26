# Can larger circulation changes identify a serious disagreement?

**Scientific R395 · Request R411, step 10 · 26 December 2026**

**Size alone can give the wrong priority on every map.** Consider a
warning based on the sizes of the circulation changes on the facing
and far sides of a ring. Suppose increasing either size, while holding
the other fixed, keeps a warning in force. This covers a cutoff on
either side, on the larger change, or on a sum with positive weights.

To catch all 146 incompatible pairs of tracings, any such rule must
also flag **at least 279 of the 1,023 pairs with two accurate answers**,
even if each velocity map gets its own rule. Use one common rule and
the lower bound rises to **474**. Both counts allow for numerical
uncertainty in every change.

An incompatible pair cannot have both estimates within 1% of any
common slowing under the [same positive calibration](RING_AGREEMENT.md).
An accurate pair has two estimates within 1% of the modeled slowing.
Each pair uses the same velocity map twice. We use the [full circulation
calculation](RING_SIGNAL.md) on the ten maps at the 9 mm release.

![The two accurate readings give much larger circulation changes on each side of the ring. At least 279 accurate pairs must raise warnings even with separate rules for each map.](r395/order.png)

## Two comparisons on one map

Use the Lower grid placement with 0.500 mm averaging. The [four
tracings](r395/readings.csv) use exactly the same velocity readings.

- **19 and 23.** The facing outline goes from 1 µm down to 1 µm up.
  The far outline goes the other way. The estimates of slowing differ
  by **2.6793 percentage points** of the modeled effect. They cannot
  both be accurate.
- **6 and 12.** Both outlines go from 1 µm left to 1 µm right. Their
  separation stays fixed. Both estimates pass. They differ by just
  **0.0409 points**.

| Size of the change around each outline | Facing, µm²/s | Far, µm²/s |
|---|---:|---:|
| Incompatible pair, 19 and 23 | 3 to 156 | 0 to 127 |
| Accurate pair, 6 and 12 | 1,773 to 1,924 | 1,720 to 1,882 |

Intervals include four times the numerical allowance, rounded outward
to whole µm²/s. Even the bottom of the second interval exceeds the top
of the first on each side. If 19 and 23 set off the warning, 6 and 12
must set it off too. There is at least one example with **strictly
larger changes on both sides on each of the ten maps**. [Examples](r395/examples.csv)

The directions of motion help explain the mismatch. The estimated
slowing comes from the difference in outward flow **across** the
outlines. A change in separation along the flight direction has
[about 25 times the local effect](RING_TANGENT.md) of a common move
of the same length in that direction. Circulation measures flow
**around** each outline. Taking magnitudes also discards the difference
between changes with matching and opposing signs.

## What if some disagreements can go unflagged?

For each incompatible pair, link it to every accurate pair with
provably equal or larger changes on both sides. One link forces at
least one error. Either the incompatible pair gets no warning or the
accurate pair gets one. Many links can have the same endpoint. Count
each affected pair just once.

| Requirement | A rule for each map | One common rule |
|---|---:|---:|
| Catch all 146 incompatible pairs | At least 279 accurate pairs flagged | At least 474 accurate pairs flagged |
| Spare all 1,023 accurate pairs | At least 141 incompatible pairs missed | All 146 incompatible pairs missed |
| Give each kind of error equal weight | At least 121 errors | At least 146 errors |

For the last row we found [sets of links](r395/certificates.csv) that
share **no endpoints**. With one common rule the 146 disjoint links
already require as many mistakes as never warning. That comparison
counts the two types of mistake equally and only uses these two
groups. If missing a problem costs more than raising a warning, the
tradeoff changes. [All counts](r395/summary.csv)

The other 1,831 pairs include cases with two misses, cases with
one miss that still allow a common value, and open results. We retain all of them in the tables. None is used as a
known good pair or a required warning here.

## If the original tracing were available

A second test compares each displaced tracing with the known
original. There are 100 misses and 138 accurate displaced estimates.
The ten unshifted originals and two open results stay separate. To
flag all 100 misses using these two magnitudes forces warnings on
**at least 93 of the 138 accurate estimates** with separate rules, or
116 with a common rule. The original reference would already be more
information than an observer normally has. [Individual counts](r395/degrees.csv)

## What is hardest to do in water?

**Producing the flow.** We still need to know whether launches can
reproduce the intended gap, tilt, circulation and core profile at the
same age. Comparing two readings of one map gives no evidence of
repeatability between launches.

**Measuring the slowing.** Save both signed circulation changes, the
positions of the two outlines and the flow across them. Magnitudes
alone can favor the wrong comparison even if the numerical errors are
small. The result leaves open whether the signs help, and whether the
uncertainty intervals let different kinds of pair give the same two
signed changes.

These counts describe the recorded tracings. They supply no probability
for an experiment. Calibration, shape and position errors, sampling,
optics, tracer slip, timing, noise, launch variation and duration
remain open.

[Proof and replay](r395/REPLAY.md) · [Plan](r395/PLAN.md) · [Checks](r395/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
