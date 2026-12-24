# The facing core narrows one way and widens the other

**Scientific R347 · Request R375 · 23 December 2026**

At an **8 mm gap**, half the original circulation starts occupying less area. Does the core get narrower in both directions? **No.** Its shorter semiaxis shrinks at **8.96 mm/s** while its longer one grows at **8.72 mm/s**. At **9 mm**, the same two changes occur, but widening wins by a little and the area grows.

![Equivalent ellipses for the facing half-circulation section. Both axes grow in isolation. With a partner, the shorter axis shrinks and the longer one grows. Only the 8 mm pair loses area.](r347/width.png)

The [isolated history](RING_SHAPE.md) shows how quickly this comparison changes. Both fixed-circulation semiaxes start growing in isolation, yet by 0.5 ms the shorter one is already smaller than at release.

## What the two widths measure

Take a slice through the near side of the left ring. Trace the [contour enclosing half its starting circulation](RING_CONTOUR.md), or 1,800 mm²/s. Give every square millimetre inside equal weight. Find the center of that area and measure how far it spreads about the center in every direction. The greatest and least spreads give two perpendicular axes.

The drawing shows the ellipse with those same spreads. Each **semiaxis** runs from its center to its edge. A full width is twice as long and changes twice as fast. The numbers describe the whole outlined shape, so an arrow need not give the velocity of a particular point on the boundary. The actual area comes from the contour itself.

The starting shape looks circular. At 8 mm the shorter semiaxis measures **1.66514 mm** and the longer one **1.66884 mm**. The difference of just **3.70 µm** is large enough to distinguish them in the calculation. The longer direction lies within 0.24° of the radial direction at both gaps. The shorter one lies almost along the ring's flight. A real release could differ.

## Following circulation and following water

Mark the water inside that boundary at release. We can follow the [same water](RING_SPIN.md) or keep adjusting the boundary to enclose the original amount of circulation. Initially the outlines coincide. [Water crossing the contour](RING_EXCHANGE.md) makes their rates different.

| Section followed | Partner | Shorter semiaxis, mm/s | Longer semiaxis, mm/s | Area, mm²/s |
|---|---|---:|---:|---:|
| Fixed circulation | Alone | +0.835 | +0.841 | +8.780 |
| Fixed circulation | 8 mm | −8.960 | +8.716 | −1.380 |
| Fixed circulation | 9 mm | −6.540 | +6.649 | +0.499 |
| Marked water | Alone | ≈ 0 | ≈ 0 | ≈ 0 |
| Marked water | 8 mm | −9.882 | +7.961 | −10.160 |
| Marked water | 9 mm | −7.437 | +5.870 | −8.281 |

*These are initial rates. Approximate zeros have unresolved signs. Numerical uncertainty is below 0.00072 mm/s for each semiaxis rate and 0.00029 mm²/s for each area rate here. Values are rounded independently.*

At both gaps the **marked water** loses area even as it widens radially. Tracking a fixed amount of circulation makes the short direction shrink more slowly and the long direction grow faster. At 9 mm that difference is enough to reverse the area change.

How much does the partner change each rate? We removed the right ring at each gap and subtracted that isolated result. In the fixed-circulation section the partner slows the shorter direction by more than the entire outward speed in isolation. It accelerates expansion in the longer direction.

| Pair minus matched isolation | Shorter, mm/s | Longer, mm/s |
|---|---:|---:|
| Fixed circulation at 8 mm | −9.795 | +7.875 |
| Fixed circulation at 9 mm | −7.375 | +5.808 |
| Marked water at 8 mm | −9.882 | +7.961 |
| Marked water at 9 mm | −7.437 | +5.870 |

*Uncertainty below 0.00107 mm/s for each difference. [All signed comparisons](r347/rates.csv)*

## Two large changes nearly cancel

At 8 mm divide each semiaxis speed by its starting length. The fractional rates for the fixed-circulation contour are **−5.381** and **+5.223** per second. Their sum gives the fractional rate of the width product. At 9 mm the sum is slightly positive. This explains why the [area result](RING_CONTOUR.md) is so sensitive to a millimetre of separation.

| Section followed | Partner | Width product | Actual area | Product minus area | Uncertainty of difference |
|---|---|---:|---:|---:|---:|
| Fixed circulation | 8 mm | −0.158336 | −0.158085 | −0.000251 | 0.000126 |
| Fixed circulation | 9 mm | +0.056939 | +0.057108 | −0.000169 | 0.0001254 |
| Marked water | 8 mm | −1.164084 | −1.163831 | −0.000253 | 0.0000429 |
| Marked water | 9 mm | −0.948767 | −0.948596 | −0.000171 | 0.0000426 |

*All columns after the gap are fractional rates in s⁻¹ or their numerical uncertainties.* For an exact ellipse the difference would vanish. The two fixed-circulation differences are unresolved by the [quarter-signal rule](r291/PROTOCOL.md). Both marked differences clear it, narrowly at 9 mm. Use the measured area for the net change.

## Does it depend on how much we mark?

| Starting circulation | Marked at 8 mm | Fixed at 8 mm | Marked at 9 mm | Fixed at 9 mm |
|---|---:|---:|---:|---:|
| 25% | −6.30 / +5.07 | −5.71 / +5.56 | −4.78 / +3.77 | −4.20 / +4.28 |
| **50%** | −9.88 / +7.96 | −8.96 / +8.72 | −7.44 / +5.87 | −6.54 / +6.65 |
| 75% | −14.83 / +12.08 | −13.57 / +13.19 | −10.60 / +8.36 | −9.33 / +9.46 |

*Shorter / longer semiaxis rates in mm/s. Uncertainty below 0.0016 mm/s per rate.* All three markings give opposite signs for the two widths at both gaps. Alone, the fixed-circulation widths both increase and the marked width rates remain indistinguishable from zero. A zero width rate can coexist with a turning shape.

This comparison concerns **one instant** in the free-space, constant-density reference. The [whole-section widths](CONCENTRATION_AND_WATER_STEP.md) weight each point by vorticity and use a different normalization. The two measures cannot be spliced into one history. Whether these changes persist, whether a whole ring retains its circulation and how closely the proposed experiment could reproduce this release remain open.

[Moments](r347/moments.csv) · [Checks](r347/checks.csv) · [Error components](r347/uncertainty.csv) · [Controls](r347/controls.json) · [Method and replay](r347/REPLAY.md) · [Next calculation](../../SESSION_HANDOFF.md#next-task)
