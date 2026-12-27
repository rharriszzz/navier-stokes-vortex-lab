# Do the two outlines meet the same rounding marks?

**Scientific R419 · Request R421 · Step 13 · 27 December 2026**

**Save the difference between the two starting heights.**
With exact local reference centers, that one signed count
and the four movement counts resolve all 66 possible
conflicts in this test. The result holds even when the
local levels on the facing and far sides fall at different
fractions of a step on the same grid.

A second option is to record **on each side** whether the
1 µm reference gap below the center occupies the same
number of steps as the 1 µm gap above. If both signed
circulation changes must also agree, just the answer from
the facing side suffices.

## Why a single grid can give different answers

Trace the facing and far outlines twice on one velocity
map. Each drawing gives an estimate of how much the partner
ring slows spreading. Could two accurate estimates give
the same record of movements as two estimates that cannot
both be within 1% of the same slowing?

The image grid stays fixed. The two local zero levels can
sit at different distances from a grid mark. We call the
offset of the marks relative to a local zero the phase.
The difference between the two phases is taken far minus
facing, with a whole spacing giving the same marks.

![At 0.8 µm between marks the movement counts can hide 66 comparisons for small negative phase differences and 56 at zero or small positive differences. The extra ten involve equal and opposite movements of 1 or 2 µm.](r419/lag.png)

At 0.8 µm spacing and a phase difference of **−0.001 µm**,
two different pairs of drawings can show two steps up
on the facing side and two down on the far side. Both
horizontal counts are zero.

- In the incompatible pair each outline moves **2 µm**.
  The facing outline starts a step below its center and
  the far outline a step above.
- In the accurate pair each moves **1 µm**. The facing
  side puts two steps in the upper gap and the far side
  puts two steps in the lower gap. Both start level with
  their centers.

That second arrangement [requires different local phases](r419/REPLAY.md#the-extra-ten).
Changing the difference to +0.001 µm rules it out. This
accounts for one extra comparison on each of the ten maps.
None of these ten fits both signed circulation changes.

## What if we only know a bound?

Suppose the phase difference can have either sign within
a bound around zero. For **every positive bound**, however
small, these are the numbers of possible conflicts when the
marks are strictly between ⅔ and 1 µm apart. Keep the four
signed movements. The horizontal offset is unreported.

| Extra information | Position only | Also require signed circulation |
|---|---:|---:|
| None | 66 | 3 |
| Facing gaps equal or unequal | 26 | 0 |
| Far gaps equal or unequal | 30 | 3 |
| Both answers | 0 | 0 |
| Starting height difference | 0 | 0 |

The same counts hold if both explanations must use exactly
the same phase difference within the bound. With zero
difference, [56 comparisons remain](RING_HIDDEN.md) on
movements alone and either side's gap answer resolves all.
Through ⅔ µm spacing, at 1 µm or against a known original,
there are no conflicts with the four movements alone.

## What is hardest to do in water?

**Producing the flow.** Check the gap, tilt, circulation and
core profiles across launches at the same age. The test
holds the flow fixed. The [initial area still grows](RING_SENSITIVITY.md)
at 9 mm while the partner slows spreading.

**Measuring the slowing.** Save each outline's vertical
position relative to its local reference before redrawing.
Check where the marks lie on each side. Check separately
for reference drift and compare independent redraws.
The difference in starting heights works here because
the reference centers are exact. [Unequal center shifts](RING_MISMATCH.md)
can complicate that comparison.

Only five positions per outline on ten maps at a 9 mm gap
are considered. The counts give possible matches, with no
claim about rates or physical tolerances. Real contour
locations, calibration, shared errors, optics, noise, sampling,
timing, tracer response, duration and launch variation are
open. No new velocity error enters.

[Proof and reader](r419/REPLAY.md) · [Examples](r419/examples.csv) · [Results](r419/results.csv) · [Next task](../../SESSION_HANDOFF.md#next-task)
