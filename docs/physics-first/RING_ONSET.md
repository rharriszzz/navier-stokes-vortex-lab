# The facing section can shrink while its peak weakens

**Scientific R350 · Request R378 · 23 December 2026**

In all seven geometries we checked, a strengthening peak implies that the area enclosing half the original circulation starts shrinking. **A weakening peak leaves the answer open.** The area can already be shrinking while the strongest rotation is still fading.

At a **9 mm gap**, the model predicts that the area starts shrinking above **3,816.7 mm²/s** of circulation per ring. The peak only starts strengthening above **3,865.3 mm²/s**. Between those values, the same amount of circulation occupies less area even as the water at the peak loses rotation. The mean rotation through the contour rises while the maximum falls.

![Each of seven rows shows the area threshold to the left of the peak threshold. None of the nine archived releases lies between them. The 9 mm example shows shrinking area and weakening peak together between 3,816.7 and 3,865.3 mm²/s.](r350/onset.png)

## Why the nine earlier releases agreed

The [nine release calculations](RING_SENSITIVITY.md) sampled seven geometries. All seven used 3,600 mm²/s per ring. Only the nominal one also used 3,240 and 3,960. None of those nine strengths landed between its two thresholds. The gold intervals in the figure come from scaling the initial rates at fixed geometry. They are predictions between or beyond the sampled strengths.

At nominal preparation the two thresholds lie below even the weakest sampled release. The whole ±10% strength range therefore gives a shrinking section and a strengthening peak. With a thinner core, a wider gap or less tilt, the interval where the two disagree lies **inside** that range. Each change affects both rings equally.

| Geometry | Area 25% | Area 50% | Area 75% | Peak | Peak minus 50% | Interval vs. ±10% |
|---|---:|---:|---:|---:|---:|---|
| Nominal | 3,137.1 | 3,111.0 | 3,068.7 | 3,155.8 | 44.8 | Below |
| Core 1.8 mm | 3,872.5 | 3,846.1 | 3,801.4 | 3,891.3 | 45.2 | Inside |
| Core 2.2 mm | 2,593.4 | 2,568.9 | 2,536.9 | 2,611.7 | 42.8 | Below |
| Gap 7 mm | 2,515.4 | 2,494.6 | 2,476.1 | 2,531.9 | 37.2 | Below |
| Gap 9 mm | 3,845.1 | 3,816.7 | 3,768.6 | 3,865.3 | 48.6 | Inside |
| Tilt 25° | 3,788.5 | 3,756.5 | 3,704.3 | 3,811.5 | 55.1 | Inside |
| Tilt 35° | 2,669.2 | 2,647.5 | 2,612.3 | 2,684.7 | 37.2 | Below |

*Thresholds and differences in mm²/s per ring, rounded independently. At a threshold the corresponding initial rate is zero. The disagreement interval runs from the area threshold to the peak threshold, excluding both endpoints. Its position relative to 3,240–3,960 is the same at all three fractions.* [Coefficients and limits](r350/zeros.csv) · [Signed differences and margins](r350/comparison.csv)

## Why the two readings can differ

Slice across the left ring where it faces the other one. Trace a line of equal normal vorticity around the peak, adjusting its level to enclose half the original circulation of that ring. Stretching along the ring pulls the section inward. Viscosity spreads rotation outward. The area responds to the balance **across the section**. For the peak, we follow the water initially at the maximum and measure the balance **at that point**.

Let *k* be the circulation per ring divided by 3,600 mm²/s. Vary both rings together at fixed shape. Their velocity and vorticity fields scale by *k*. The peak stays in place, and so does the initial contour because the target circulation scales with it. The stretching contributions grow with *k*. The viscous contributions to the two rates stay fixed. At the nominal 8 mm gap, 2 mm core scale and 30° tilt per ring, the [two balances](r350/REPLAY.md#two-rates-at-the-same-geometry) give

- Initial area rate ≈ (8.78022 − 10.16032 *k*) mm²/s.
- Fractional peak rate ≈ (−1.00568 + 1.14725 *k*) per second.

The inward flow balances spreading at a lower strength than the stretch required to sustain the peak. The peak sits 0.0665 mm inward from the geometric line. The earlier [centerline threshold](RING_THRESHOLDS.md#critical-circulation) of about 3,147 mm²/s applies to a different point.

## How large is the disagreement?

These are calculated rates at the midpoints of the three half-circulation intervals inside the strength range. Both rates are negative. The effect is small enough that a measurement of the peak alone could miss the initial concentration.

| Geometry | Circulation per ring, mm²/s | Area rate, mm²/s | Fractional peak rate, s⁻¹ |
|---|---:|---:|---:|
| Core 1.8 mm | 3,868.7 | −0.05150 | −0.00720 |
| Gap 9 mm | 3,841.0 | −0.05589 | −0.00632 |
| Tilt 25° | 3,784.0 | −0.06435 | −0.00726 |

At these midpoints numerical sensitivity is below 0.00065 mm²/s for area rate and 0.00025 s⁻¹ for peak rate, including the uncertainty in midpoint location. Sensitivity in the half-circulation threshold difference is below 0.52 mm²/s. All 21 comparisons pass the strict quarter-signal rule. Very close to either threshold the sign of an individual rate can remain unresolved. [Peak checks](r350/checks.json) · [Reconstructed releases](r350/samples.csv) · [Error calculation](r350/REPLAY.md#uncertainty-and-decisions)

For a measurement, track the area as well as the peak. These constant-density calculations cover the instant of release for equal rings of 15 mm radius at fixed viscosity. A change in nozzle speed could change several properties at once. The intervals give no joint preparation tolerance, duration or evidence of whole-ring contraction. The [section can widen in one direction](RING_WIDTH.md), and fixing circulation by construction leaves [retention and sustained contraction](r291/PROTOCOL.md) to be checked separately. Compressible rotating-water evolution remains unqualified.

[Preset checks](r350/PLAN.md) · [Derivation and replay](r350/REPLAY.md) · [Resources and hashes](r350/resources.txt) · [Next calculation](../../SESSION_HANDOFF.md#next-task)
