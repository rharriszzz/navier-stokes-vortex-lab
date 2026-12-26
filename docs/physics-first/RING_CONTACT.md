# How much recording error can hide a tracing disagreement?

**Scientific R401 · Request R414 · 26 December 2026**

**About 0.2165 µm per tracing** can make two different changes in
outline spacing look identical. Below the exact bound of **√3/8 µm**,
the two groups stay separate on all ten modeled velocity maps. At the
bound, 96 matches become possible. Requiring the changes in circulation
around both outlines to agree leaves **three**, one on each Narrow map.

We want to measure how much a second vortex ring slows the spreading
of the first. We estimate this from water flowing **across** two
outlines, one facing the other ring and one on the far side. Two
people can trace the same image differently. In one group of pairs,
both estimates are within 1% of the modeled slowing. In the other,
no common slowing could put both estimates within 1%.

[Exact positions](RING_SEPARATION.md) distinguish those two groups.
Here we ask what happens if the number saved for the spacing between
outlines is slightly wrong. We leave the actual tracings, velocity
readings and estimates of slowing untouched. Each tracing has one
recorded spacing along the direction of flight. Every use of that
tracing carries the same error.

![On the Narrow point map, opposite recording errors move two changes from −2.598 and −1.732 µm to the same −2.165 µm. Adding circulation leaves the first match on Narrow, delays it on Lower and Wide, and rules it out on Upper.](r401/contact.png)

## How four errors close one gap

On the Narrow grid with point readings, compare [tracings 3 and 19
with 23 and 24](RING_SEPARATION.md#one-of-the-closest-matches).
One pair gives incompatible estimates. The other gives two accurate
ones. Both can report the same circulation changes of zero on the
facing side and about −210.223 µm²/s on the far side under the
[shared numerical allowance](RING_ALLOWANCE.md).

| Tracings | Actual change in spacing | Start error | End error | Reported change |
|---|---:|---:|---:|---:|
| 3 → 19, incompatible | −2.598 µm | −0.2165 µm | +0.2165 µm | −2.165 µm |
| 23 → 24, both accurate | −1.732 µm | +0.2165 µm | −0.2165 µm | −2.165 µm |

Subtract the start error from the end error. Each reported change can
move by twice the error bound h. The two changes can therefore move
toward each other by at most 4h. The smallest gap is √3/2 µm. These
four different tracings let us close it exactly at h = √3/8 µm.
The common change is −5√3/4 µm. The table rounds the values.

The same four tracing numbers give the first match for point readings
and both square widths at the Narrow placement. That is **one pattern
on three maps** of a single release.

## Why the smallest gap can be harder to hide

On the Wide point map, two records can also come within 0.866 µm
while matching in circulation. Both end at tracing 23 after we put
them in the order required by the circulation signs. The error at 23
moves both changes equally. Only the two start errors can close the
gap, so each needs room to move by about **0.433 µm**.

On that same map a **larger gap of 1 µm** can close at just
**0.250 µm per tracing**. Compare 9 → 13 with 24 → 23. There are
four different tracings again. [Exact readings and orders](r401/REPLAY.md#examples-and-cross-checks)

This explains why only three of the [eight closest circulation
matches](r400/links.csv) reach the earliest bound. The other five
share a tracing whose error cancels. With spacing alone, 96 of 172
closest comparisons reach it. In the other 76 the same cancellation
doubles the necessary bound.

## What changes with a known original?

If the original is known, subtract it first and give its spacing zero
error. Now compare one missed estimate with one accurate estimate.
Each change can move by h. The closest gap is (√3 − 1)/2 µm,
so the first match needs **(√3 − 1)/4 µm**, about **0.1830 µm**.
Requiring circulation agreement raises that bound to **0.2500 µm**.
For example, on Narrow, 0 → 2 gives −0.500 µm and a miss. The change
for 0 → 18 is zero and the estimate passes. Errors of +0.250 and
−0.250 µm make both readings −0.250 µm.

These two problems compare different groups. The known-original
result concerns individual misses and passes. The two-tracing result
concerns pairs of estimates.

## How many matches can hold at once?

A match joins one record from each group on the same map. A record
is a comparison of two tracings. Disjoint matches cannot reuse a
record, though they can share a tracing. At the **earliest bound
across all ten maps** for each row, all individual matches in that
row can hold together with one assignment per map.

| Reference | Required changes | First h in µm, rounded | Maps at first h | Matches together | Disjoint |
|---|---|---:|---:|---:|---:|
| Two tracings | Spacing | 0.2165 | 10 | 96 | 20 |
| Two tracings | Spacing and circulation | 0.2165 | 3 | 3 | 3 |
| Known original | Spacing | 0.1830 | 10 | 76 | 20 |
| Known original | Spacing and circulation | 0.2500 | 3 | 3 | 3 |

Now allow **each map its own first bound** and require circulation
agreement. There is no contact on either Upper map because the
circulation changes cannot match at any spacing error. On the other
eight maps the first bounds vary by grid placement.

| Grid | Maps | Two tracings, first h | Known original, first h |
|---|---:|---:|---:|
| Lower | 2 | √3/4 µm | √3/2 µm |
| Upper | 2 | None | None |
| Narrow | 3 | √3/8 µm | 1/4 µm |
| Wide | 3 | 1/4 µm | √3/4 µm |

Summing those separate first contacts for two tracings gives
**17 individual matches, 11 together and 10 disjoint together**.
All the required spacing errors are compatible within each map.
It is the shared circulation values that prevent the other combinations.
For example, either of the two first matches on Wide can occur.
They require conflicting values on the facing side. With the original
known, all 16 individual matches at the maps' own first bounds can
hold together without record reuse.

[Every comparison](r401/thresholds.csv) · [First contacts](r401/contacts.csv) · [Constructions and bounds](r401/bounds.csv) · [By map](r401/summary.csv) · [Totals](r401/totals.csv)

## What is hardest to do in water?

**Producing the flow.** Check whether the gap, tilt, circulation and
core profiles repeat at the same age across launches. All ten maps
use a single 9 mm release. Its area [still grows](RING_SENSITIVITY.md)
even though the partner slows the growth. Recording errors tell us
nothing new about launch repeatability.

**Measuring the slowing.** Keep the individual outline coordinates,
their common reference and the identity of each reused tracing with
the velocity map. A useful check is to record the spacing again for
the same saved outlines, then compare that variation with what happens
when someone draws the outlines again. Moving an outline can change
the measured flow as well as the spacing.

The finite comparison uses five positions per outline. It leaves
1,831 other pairs and two unresolved known-original readings outside
the tested groups. At unchanged spacing, [40 pairs still gave two
misses](RING_SEPARATION.md#what-the-separation-cannot-tell-us).
We have no measured distribution of recording or tracing errors.
Shape changes, calibration, sampling, timing, noise, optics, tracer
slip and duration could change the priorities. These bounds give
no camera tolerance or experimental failure rate.

[Plan](r401/PLAN.md) · [Proof and replay](r401/REPLAY.md) · [Checks](r401/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
