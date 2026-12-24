# What if the averaging width is unknown?

**Scientific R373 · Request R394 · 24 December 2026**

Suppose a velocity map provides one reading every 0.500 mm. Each reading averages a small square, and we know only a range for the square’s width. At the 7 mm gap, **assuming a width of 0.500 mm works for every true width from 0.490 to 0.500 mm** at every position of the grid. The estimate of how much the partner slows spreading stays within 1% in this model.

We can also let both widths vary. Each row gives a sufficient combination, including all the values between its endpoints.

| Width used in reconstruction | Actual width of the averaged square | Upper bound on absolute error with sensitivity |
|---:|---:|---:|
| 0.500 mm | 0.490–0.500 mm | 0.99035% |
| 0.475–0.500 mm | 0.493–0.500 mm | 0.99080% |
| 0.450–0.500 mm | 0.496–0.500 mm | 0.99116% |
| 0.418–0.500 mm | 0.500 mm | 0.99125% |

The last row recovers the [known full-square result](RING_JOINT_SHIFTS.md). The percentages are rounded up. The test includes the original requirement that the margin from 1% exceed four times its sensitivity.

![Three choices of assumed width cover actual widths near 0.500 mm. The dots mark the first sufficient steps.](r373/true_width.png)

## Why the distinction matters

At the same location, with no correction, [point samples](r356/comparison.csv) gave an overestimate of 0.96847% and [full squares](r367/bernstein.csv) gave 1.02176%. **Changing what each reading averages can move the estimate across the 1% line** even when the spacing stays the same.

Here we calculated how the reconstructed flow changes as the true squares grow, with the correction held fixed. We checked this calculation by integrating the changes from point samples up to full squares. All 36 comparisons agreed with the direct differences to within 9 × 10⁻¹⁴ mm²/s.

The bound on the change is still broad. It allows contributions around the outline to reinforce each other even when they largely cancel. For a true width of 0.489 mm with a full correction the result is inconclusive. The table therefore gives no minimum accuracy requirement for a measuring device. The model uses exact square averages at release and known signed half-circulation outlines. It does not yet cover every possible true width with one correction.

[Plan](r373/PLAN.md) · [Width combinations](r373/summary.csv) · [Individual tests](r373/rectangles.csv) · [Direct checks](r373/integrals.csv) · [Method and replay](r373/REPLAY.md) · [Resources](r373/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
