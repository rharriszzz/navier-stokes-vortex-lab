# The marked water spins faster even as the peak weakens

**Scientific R345 · Request R373 · 23 December 2026**

At a **9 mm gap**, the strongest rotation in the facing section starts to fade. Yet the water that starts inside the half-circulation contour spins faster on average. Its mean vorticity rises at a fractional rate of **+0.252 per second**. At **8 mm** the mean rises faster, at **+0.467 per second**. In isolation it falls at **−0.697 per second**.

![At 9 mm only the mean for the marked water rises. Shrinkage contributes plus 0.949 per second and circulation loss contributes minus 0.697. At 8 mm all three readings rise and in isolation all fall.](r345/spin.png)

## What happens to the same water?

Imagine marking the water in one slice of the left ring where it faces its partner. At release, the mark covers about **8.730 mm²** and contains **1,800 mm²/s** of circulation, half the ring's original value. Divide circulation by area to get the mean rotation through that slice, about **206.18 s⁻¹**. We use signed normal vorticity to measure rotation.

At 9 mm, viscosity carries circulation out of the marked water at **1,254.77 mm²/s²**. Meanwhile the marked cross section shrinks at **8.281 mm²/s** as the water stretches along the ring. Divide each change by its own starting value. Area falls faster in proportion, so circulation per unit area rises.

| Facing section | Area contribution | Circulation contribution | Marked mean | Local peak | Mean at fixed circulation |
|---|---:|---:|---:|---:|---:|
| Isolated | ≈ 0 | −0.69709 | **−0.69709** | −1.00568 | −1.00570 |
| 8 mm gap | +1.16383 | −0.69712 | **+0.46671** | +0.14157 | +0.15809 |
| 9 mm gap | +0.94860 | −0.69709 | **+0.25150** | −0.06903 | −0.05711 |

*Initial fractional rates in s⁻¹, rounded independently.* The area contribution is positive when the marked section shrinks. Add the first two columns to obtain the marked mean rate. The isolated area rate is indistinguishable from zero. Numerical uncertainties for the three readings are below 0.000015 s⁻¹ for the marked mean, 0.000008 for the peak and 0.000003 for the fixed-circulation mean.

## Why do the readings disagree at 9 mm?

- **At the [peak](RING_SECTIONS.md)** we follow the point that starts with the strongest rotation. Viscosity weakens that sharp maximum faster than stretching raises it. Rotation can still increase elsewhere in the slice.
- **In the marked water** viscosity redistributes rotation within the section. Only the net transfer across the material boundary changes its circulation. The fractional loss is smaller than at the peak.
- **Inside the [fixed-circulation contour](RING_CONTOUR.md)** the boundary moves through water to keep enclosing 1,800 mm²/s. The [net area it picks up](RING_EXCHANGE.md) is 8.780 mm²/s. That exceeds the marked section's shrinkage of 8.281 mm²/s. The contour grows, so the mean inside it falls.

The extra water at the rim carries about **142.91 s⁻¹** of vorticity, below the starting mean of **206.18 s⁻¹**. Replacing the lost circulation there takes more area than it would at the mean. That accounts for the **0.30861 s⁻¹** difference between the two mean rates at 9 mm. At 8 mm the stronger squeeze lets both means rise.

## Does the choice of boundary matter?

| Marked fraction of original circulation | Isolated | 8 mm | 9 mm | 8 mm minus isolated | 9 mm minus isolated |
|---|---:|---:|---:|---:|---:|
| 25% | −0.86795 | +0.28615 | +0.07363 | +1.15410 | +0.94158 |
| **50%** | **−0.69709** | **+0.46671** | **+0.25150** | **+1.16381** | **+0.94859** |
| 75% | −0.46473 | +0.71550 | +0.49601 | +1.18024 | +0.96075 |

*Fractional rates of the marked mean in s⁻¹.* All three markings give the same signs. The partner changes the rate mainly by shrinking the marked area. Uncertainty is below 0.000034 s⁻¹ for each rate and 0.000067 for each paired difference. The change in the viscous contribution from isolation is too small to resolve at 9 mm for any fraction. At 8 mm it is resolved for the 50% and 75% markings. All decisions use the [quarter-signal rule](r291/PROTOCOL.md).

## Limits and checks

The mean weights each parcel by its **current area in the slice**. It does not tell us how many parcels spin faster. This is a constant-density calculation at release in the symmetry plane. We have no paired time series, evidence of whole-ring retention or demonstration of sustained concentration. Preparing these rings in water and qualifying a compressible calculation remain open.

We checked the circulation rate by differentiating the velocity integral around a moving loop, integrating through the interior with changing area weights and using the two directional rates at the rim. The three checks agree with the marked mean rate within 0.000000005 s⁻¹. Their shared inputs limit what this agreement tells us about the physical model.

The [map of local changes](RING_PARTITION.md) shows how a declining peak at 9 mm can coexist with increasing rotation over 50.78% of the marked area.

[Signed rates and decisions](r345/rates.csv) · [Budgets and refinements](r345/budgets.csv) · [Uncertainty](r345/uncertainty.csv) · [Controls](r345/controls.json) · [Derivation and replay](r345/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)
