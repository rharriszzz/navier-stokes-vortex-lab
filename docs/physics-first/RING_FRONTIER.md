# Which tracings match first if we halve the reference shift?

**Scientific R405 · Request R419 · 26 December 2026**

**Wide comes first at ¼ µm of error per saved coordinate.** Wide
and Narrow name two placements of the sampling grid. On all three
Wide maps, **13 → 17 and 23 → 12** can give identical movements of
both outlines and identical signed changes in circulation. The two
pairs need no reference shift at all. At half the earlier shift
allowance, Narrow needs about **0.300 µm** per coordinate.

We want to measure how much one vortex ring slows the spread of
another. On the same velocity map, draw an outline on the side
facing the other ring and another on the far side. Draw them again.
How far did each outline move along the direction of flight, and
how much did circulation around it change? These movements compare
drawings of one image. No time has elapsed in the water.

In one pair of drawings the two estimates of slowing cannot both
be within 1% of a common value. In the other pair both estimates
are within 1% of the modeled slowing. If the four reported changes
agree, a warning based only on those changes cannot distinguish
the pairs in every case.

![The reference allowance runs along the horizontal axis. Wide first matches at 0.2500 µm per coordinate. Narrow needs 0.2998 µm at half shift, ties Wide at a shift of 0.0915 µm and reaches ⅙ µm at 0.1332 µm.](r405/frontier.png)

## Why Wide wins at half shift

There are two ways to spoil a recorded position. A saved outline
coordinate can be off by up to **h/2**. Reusing that coordinate
reuses the error. The reference can also shift by up to **g** per
tracing, moving both coordinates together. The first kind of error
can change the spacing by up to h. The second leaves it unchanged.

[The earlier Narrow example](RING_REGISTRATION.md) used g ≈ 0.133173 µm.
Halve that allowance to about **0.066587 µm**. Here are the first
matches at that setting. All ten maps use the same modeled 9 mm
release, grid pitch and 0.500 mm correction. The width of the
averaging square varies from a point to a full grid cell.

| Placement | Error per coordinate h/2 | Spacing allowance h | Tied comparisons across widths |
|---|---:|---:|---:|
| Wide | **0.250000 µm** | 0.500000 µm | 3 |
| Narrow | 0.299840 µm | 0.599679 µm | 3 |
| Lower | 0.433013 µm | 0.866025 µm | 4 |
| Upper | No match | No match | 0 |

**Wide.** The second pair is read in reverse order, so all four
signs reverse together. Both far outlines move from down to right.
Their saved movements agree automatically. Any difference in the
reference shifts between the two movements would spoil that agreement.
The facing movements therefore have to close a full **1 µm** gap
using the saved coordinates alone.

| Tracings on Wide, point readings | [Estimated slowing](r387/assignments.csv) in mm²/s | Facing move before recording | Facing move after recording |
|---|---:|---:|---:|
| 13 → 17, incompatible | 8.298 → 8.121 | −1.366 µm | −0.866 µm |
| 23 → 12, both accurate | 8.321 → 8.211 | −0.366 µm | −0.866 µm |

Record the right facing position ¼ µm lower along flight and the
down and up positions ¼ µm higher. The right position starts the
first movement and ends the second, so its error counts twice. This
adds ½ µm to the first reading and subtracts ½ µm from the second.
Anything smaller falls short. Both far movements stay at +1.366 µm.
The two circulation changes can also agree at about −308.868 and
−704.674 µm²/s under the [shared numerical allowance](RING_ALLOWANCE.md).

**Narrow.** Of 377 comparisons in which the circulation changes
can agree, just **three** can match the change in spacing below
h = ½ µm. All compare 17 → 21 with 0 → 23 on Narrow. The facing
movements share the same end position, so only two saved errors
can help close their 0.866025 µm gap. Four distinct tracing shifts
can help too. At half shift the four can supply only 0.266346 µm
together. This leaves 0.599679 µm for the two saved errors.
[An exact assignment](r405/REPLAY.md#the-half-shift-example)
also makes the far movements agree.

## When a steadier reference helps

| Allowed shift g per tracing | First error per saved coordinate | Where the first match occurs |
|---|---:|---|
| Zero through about 0.091506 µm | ¼ µm | Wide, joined by Narrow at the upper endpoint |
| From there to about 0.133173 µm | √3/4 − 2g | Narrow, with Wide tied at the lower endpoint |
| From about 0.133173 µm onward | ⅙ µm | Narrow |

In the middle range, cutting g by 0.010 µm raises the first
coordinate bound by 0.020 µm. At the lower end of that range,
**six** comparisons tie. From there, even perfect stability leaves
the Wide example. At the other end the spacing difference itself
prevents an earlier match. A constant offset cancels everywhere.

The reverse question shows the change of winner clearly. Just below
¼ µm per coordinate a shift of slightly more than 0.091506 µm is
needed. At **exactly ¼ µm** the least shift drops to zero.
Use the [exact endpoints](r405/REPLAY.md#the-switch-between-wide-and-narrow)
when checking equality. [Look up any allowance](r405/REPLAY.md#look-up-a-bound)

## How much does the choice of reference matter?

With the original spacing known, each drawing is compared with
the same original. Its shift cancels. Only two shifts remain.
At half shift, nine comparisons tie for the first combined match.
Three are on Narrow and six on Wide. The coordinate error bound
is **√3/4 ≈ 0.433013 µm**. The groups now compare a miss and a
pass against the known original.

| At half shift across ten maps | Movements alone, first h/2 | Also require both circulation changes, first h/2 |
|---|---:|---:|
| Pairs of drawings | 0.125000 µm | 0.250000 µm |
| Known original spacing | 0.183013 µm | 0.433013 µm |

Each tie answers whether one comparison can match. Different
comparisons can require different errors. The 1,831 other pairs and
two unresolved original readings remain outside the groups.

[Every map](r405/summary.csv) · [Half shift](r405/half.csv) · [All intervals](r405/pieces.csv) · [Ties](r405/ties.csv) · [Assignments](r405/witnesses.csv)

## What is hardest to do in water?

**Producing the flow.** I would first check whether the gap, tilt,
circulation and core profiles repeat across launches at the same age.
At 9 mm the modeled partner slows spreading by [8.281 mm²/s](RING_SENSITIVITY.md)
while the area still grows at 0.499 mm²/s. Revisiting the readings
does not test launch repeatability or establish contraction.

**Measuring the slowing.** I would separate three checks on the
images before deciding whether a steadier reference would help.

1. Track a fixed, calibrated mark beside the outlines through the
   filled tank. Along flight, half the span of its apparent positions
   gives the smallest g covering that sequence after removing a
   constant offset. Include uncertainty in locating the mark.
2. Keep the outlines fixed. After correcting for that common shift,
   compare each saved coordinate with an independently known position
   in the same frame. Bound the absolute discrepancies, including
   calibration and reading uncertainty, to estimate h/2. Check that
   reused positions keep their values. Repeatability alone can miss
   a fixed recording bias.
3. Now redraw independently on the same image. Recheck which velocities
   enter each estimate. Changes of shape or of the sampled flow fall
   outside the two recording errors here.

Use bounds in µm for both effects on the same set of tracings.
A coordinate allowance below the solid line rules out equality
for these pairs when both circulation changes must agree. On or
above it, some allowed errors can hide the distinction.
Measured scatter alone supplies no guaranteed bound on future errors.
Actual recording rules, optics, timing, noise, calibration, tracer slip,
sampling, launch variation and duration remain open. These results
give neither a camera tolerance nor a failure probability.

[Plan](r405/PLAN.md) · [Proof and replay](r405/REPLAY.md) · [Checks](r405/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
