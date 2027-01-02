# How much outward flow can identical square averages hide?

**Scientific R439 · Request R461 · 2 January 2027 UTC**

**At a 9 mm gap, all 220 velocity readings can stay the same while
a smooth change in the flow uses up the remaining numerical margin.**
In one example the speed difference on the measured patches stays
below **0.898 µm/s**. We have no evidence that the tank produces or
excludes this difference.

The missing information is how quickly the **difference between two
possible velocity fields** can vary across the image. Call its maximum
allowed spatial slope L, in inverse seconds. For example, at L = 0.001 s⁻¹,
that difference can change by at most 0.5 µm/s between locations
0.500 mm apart. L needs independent evidence. Reading slopes off the
reconstructed map cannot supply it.

| Independent upper bound on L | What the same square readings allow |
|---|---|
| **0.000776861 s⁻¹ or smaller** | The calibrated change stays inside the smaller margin for every admissible difference. |
| **0.001 s⁻¹** | Unresolved. The upper bound is too large and both examples are too small. |
| **0.008540364 s⁻¹ or larger** | A smooth wave fits the allowance and can use up the smaller margin. Reversing its sign reverses the change. |

The two reported endpoints are about **11-fold apart**. These tests
leave the sharp threshold open. The [exact comparisons](r439/decisions.csv)
use fractions. Each printed protective slope rounds down and each
example rounds up, strictly away from contact.

![The facing outline crosses 26 square edges. Inside one marked square a local velocity change and a wave each average to zero. On a logarithmic scale the sufficient limit and wave example leave an unresolved interval.](r439/square_flux.png)

The dark line is the original outline. The central panel shows a
change confined to the shaded region. The wave in the right panel
continues over the patch. Each square spans a whole period in each
direction. The arrows cancel in the square average, even where they
carry fluid across the line.

## What stays fixed

Use the [Lower placement](RING_VELOCITY.md) with **full squares**.
The pitch, averaging width and width used for the correction are
all 0.500 mm. Keep both lab components x and z. The facing and far
outlines on the left ring each enclose half the original circulation.
They stay fixed throughout the comparison. So do the reconstructed
velocities and their two outward integrals.

In the [original release model](RING_SENSITIVITY.md), the facing area
starts growing at **8.780 mm²/s** in isolation and **0.499 mm²/s** in
the pair. The partner slows spreading by **8.281 mm²/s**. The area
still grows. The original 1% target concerns the slowing.

The [recovered numbers](r439/reference.csv) give a signed discrepancy
of **−0.934478%**. After allowing four times the earlier numerical
sensitivity, the smaller remaining margin is **0.058173 percentage
points**. The larger one is **1.927129 points**. The smaller corresponds
to about 0.0045044 mm²/s of flow difference at the central reference
scale. The [point-reading case](r379/REPLAY.md#why-the-cutoff-is-open)
leaves less room and is a different observation.

Let J be the change in **true outward flow** at the facing outline
minus the change at the far outline, in mm²/s. The original factor K
and paired minus isolated rate E set the reference scale
S = 100 K/E ≈ −12.91464 points per mm²/s. A positive J spends the
smaller margin because S is negative. A negative J spends the larger
one. The comparison is between **S J and the room left on that scale**.

A different velocity field could also change the actual partner
effect. We have held the estimate fixed. Using up this room establishes
neither an error in a new measurement nor a rate for a moving contour.

## Two ways to check the question

**Protect the margin.** At each point of an outline, subtract the
zero mean of the velocity difference in its nearest measured square.
The speed difference there is at most L times the mean distance to
points in the square. Bounding this distance by its root mean square,
then integrating, gives **|J| ≤ 5.929505 L** with lengths in mm.
Using the [spread of squared distances](r439/REPLAY.md#an-improvement-from-the-same-square)
reduces that to **5.797738 L** on the represented outlines. These
rounded geometry bounds precede the separate numerical sensitivity
allowance below. Both add the two sides conservatively.

**Exhibit hidden flow.** A [local change](r439/REPLAY.md#one-arc-inside-one-square)
affects a short segment on the facing side and stays more than
23 µm from every edge. It can use up the smaller margin at a slope
allowance of 0.839002080 s⁻¹. A [wave](r439/REPLAY.md#a-wave-across-both-patches)
uses many arcs on both sides. Opposite changes on the two sides
reinforce each other in J. The local construction uses about **98 times**
the slope allowance of the wave.

Both are smooth incompressible snapshots. Both leave every square
average, the entire normal vorticity map and circulation unchanged.
Both admit either sign and zero. The [construction](r439/REPLAY.md#why-the-snapshots-preserve-the-readings)
includes the regions where the wave fades away. No fit to the velocities
or search over wavelengths or placements enters the examples.

| Test with numerical sensitivity included | Positive J spends the smaller margin | Negative J spends the larger margin |
|---|---:|---:|
| Sufficient L using root mean square distance | 0.000759598 | 0.025163754 |
| Sufficient L using the improved bound | **0.000776861** | **0.025735658** |
| L that admits the wave example | **0.008540364** | **0.282922737** |
| L that admits the single arc example | 0.839002080 | 27.794223599 |

All entries are in s⁻¹. With the sign unknown, check both directions.
The [numerical checks](r439/REPLAY.md#independent-checks) include both
origins, the original refinement costs, new integral bounds, a second
curve representation, area integrals and an independent 50-digit
calculation on all 108 arcs. Only the new integral enclosures on the
stored curves have a rigorous quadrature error bound here. The
underlying release and calibration sensitivities remain estimates.

## Try a slope

From the repository root, [the reader](../../physics_first/ring_square_flux_query.py) takes a decimal
or a fraction in inverse seconds.

```bash
python3 -BS -m physics_first.ring_square_flux_query 0.001
```

At this slope the conservative upper bound on |S J| is 0.074881667
points. The wave demonstrates at least 0.006811502 points. Those
numbers straddle 0.058172707. At 0.009 s⁻¹ the wave alone demonstrates
at least 0.061303523 points, enough to settle the smaller side.

## What is hardest to do in water?

**Producing the flow.** Can detached launches repeat the gap, tilt,
circulation, core profiles and wake at a common age? Compare each
pair with its matched single ring. This calculation uses only the
initial geometry. It establishes no launch tolerance, required pump
setting or duration of contraction.

**Measuring it.** At the sufficient slope the unresolved difference
can change by at most **0.3884305 µm/s over 0.500 mm**. Even sliding a
0.500 mm square to a new center inside the wave's flat region leaves
its average unchanged if the whole square stays there. Seek a
finer, independently calibrated view through the filled tank that
resolves variation **inside** the squares. Establish its averaging
footprint, registration and uncertainty on both velocity components.
It would still need a defensible bound between its own samples.
Alternatively, justify a smoothing estimate using the actual free
time and bounds on the input flow. Neither follows from a clean
reconstruction on the same grid.

Keep raw readings, time since detachment, orientation, the reference
for each position, uncertainty and both original outlines. Record
whether each outline still closes. Redrawing an outline introduces
another source of change. The sharp slope threshold and a physical
bound on L both remain open.

[Question that led here](../literature/2027-01-01/LOOPS.md#what-extra-evidence-could-settle-a-measurement)
· [Frozen plan](r439/PLAN.md)
· [Proof, data and replay](r439/REPLAY.md)
· [Checks and timings](r439/resources.txt)
· [Next task](../../SESSION_HANDOFF.md#next-task)
