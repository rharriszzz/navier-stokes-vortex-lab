# Can two small uncertainties together hide a difference?

**Scientific R420 · Request R421 · Step 14 · 27 December 2026**

**Yes.** On the ten maps at a 9 mm gap, the saved height
difference resolves every comparison if either the local
mark alignments coincide or the two reference centers are
exact. If both are uncertain, **36 comparisons can match
for arbitrarily small positive bounds** at any spacing
strictly between ⅔ and 1 µm. Even keeping both starting
heights and all four reference gap counts leaves these 36.
Three also fit both signed circulation changes on Narrow.

## What is being compared?

Draw the facing and far outlines twice on the same velocity
map. Each drawing gives an estimate of the initial slowing
of spreading due to the partner ring. A conflict means two
accurate estimates can leave the same record as two estimates
that cannot both be within 1% of any one slowing.

Keep each outline's horizontal and vertical movement in
signed steps. Save its initial height relative to the
local center reference, or just the facing height minus
the far height. Optionally save the number of steps in each
1 µm interval below and above each reference. The grid and
references stay fixed while redrawing.

Two quantities can be uncertain in interpreting one record.

- **Center location.** Each reference is displaced by the
  same amount from its own local zero. Its magnitude is
  bounded by ρ. With [the same mark alignment](RING_BASELINE.md)
  on the two sides, this changes both starting counts equally.
- **Alignment.** The two sets of local levels can fall at
  different fractions of a step on one grid. Bound that
  difference by ν, taking the shorter distance around one
  step. With [exact centers](RING_LAG.md) the starting
  height difference still resolves every comparison.

Each proposed explanation can have different values within
the same bounds. If both effects are present, the common
displacement can take just **one** reference across a
rounding tie.

## How many can match?

![At 0.8 µm spacing, 36 position conflicts remain with both allowances positive and all gaps saved. At 0.9 µm there are 66 if both exceed 0.2 µm. At zero on either axis there are none.](r420/coupling.png)

Let δ be the spacing in µm. Neither allowance exceeds half
a step. For ⅔ < δ < 1, both starting counts give the same
results as their difference. With the horizontal alignment
unreported, these are the exact rules.

| Information saved with movements and starts | First 36 comparisons | Another 30 comparisons |
|---|---|---|
| No gap counts | ρ > 0 and ν > 0 | ρ > 1 − δ and ν > 0 |
| Both gaps on both sides | ρ > 0 and ν > 0 | ρ > 2(1 − δ) and ν > 2(1 − δ) |

Equality at a threshold excludes that group. With all
gaps saved at 0.8 µm spacing the second group would need
more than half a step. At 0.9 µm, **0.200 µm** on either
allowance rules it out, while **0.201 µm on both** lets
all 66 match. Knowing the horizontal alignment removes
20 from the first group. None of the second group fits
both signed circulation changes.

Through ⅔ µm spacing, at 1 µm or against an identified
original, the movements alone separate all comparisons.
These conclusions cover the five positions per outline,
one fixed rounding rule and the retained numerical allowances.

## What is hardest to do in water?

**Producing the flow.** I would still check repeatability
of gap, tilt, circulation and core profiles at matched ages.
The partner can [slow spreading while area still grows](RING_SENSITIVITY.md).
This comparison changed no velocity or launch.

**Measuring the slowing.** Preserve the starting positions,
the local reference marks and how the two sides are aligned.
Test the alignment together with center location. In the
[Narrow example](r420/REPLAY.md#narrow-example)
two explanations reverse the signs of both offsets. Knowing
their direction could help. Check drift and independent
redrawing separately.

These counts describe possibilities. They give no likelihood
or equipment tolerance. Real contours, calibration, shared
errors, optical distortion, noise, sampling, timing, tracer
response and duration remain open.

[Exact conditions and reader](r420/REPLAY.md) · [Counts](r420/groups.csv) · [Examples](r420/examples.csv) · [Next task](../../SESSION_HANDOFF.md#next-task)
