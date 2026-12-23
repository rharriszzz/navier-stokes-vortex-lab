# Just over half the marked area gains rotation at both gaps

**Scientific R346 · Request R374 · 23 December 2026**

At a **9 mm gap**, the strongest point in the facing section starts to weaken. Local rotation still increases over **50.78%** of the marked area. At **8 mm** the share is **51.66%**. In isolation it is **46.54%**. The second ring shifts the balance toward stronger rotation, with almost half the area still losing it.

![Maps of the marked section. The forward part gains rotation. The lower plots show where the peak falls relative to the dividing line, just inside the weakening region at 9 mm.](r346/partition.png)

## Reading the map

Take a slice through the left ring where it faces its partner. Mark the water that encloses half the ring's original circulation. The slice covers about **8.73 mm²** and contains **1,800 mm²/s** of circulation. At each point we ask whether that water starts spinning faster as it moves. Our measure of rotation is the signed vorticity perpendicular to the slice.

Teal marks the forward part, where rotation increases. Rust marks the part where it decreases. At 9 mm the dividing line rises just above the peak near the center and bends down toward both edges. This leaves the peak on the weakening side, even though the teal region is a little larger. The lower plots enlarge the vertical scale so we can see the bend.

**How much of the swirl starts on the gaining side?** Each square millimetre counts equally for area. For circulation it contributes in proportion to its starting rotation. At 9 mm the gaining region covers **4.433 mm²** and carries **911.79 mm²/s** of the marked circulation.

| Facing section | Area gaining rotation | Circulation in that area | Area share change from isolation | Circulation share change from isolation |
|---|---:|---:|---:|---:|
| Alone | 46.543% | 45.984% | — | — |
| 8 mm gap | 51.665% | 51.641% | +5.122 points | +5.657 points |
| 9 mm gap | 50.777% | 50.655% | +4.234 points | +4.671 points |

*All changes compare initial shares in percentage points. Numerical uncertainty is below 0.0017 points for each area share and 0.0024 for each circulation share. For differences the limits are 0.0033 and 0.0047 points respectively. Figures are rounded independently.*

## How a small majority changes the mean

A point can gain a little rotation or a lot. To check the [previous result for the marked mean](RING_SPIN.md), we add up the local changes over each side of the line. We also account for how much area each moving piece of water gains or loses.

| Facing section | Gains | Losses | Sum | Sum divided by starting circulation | Change from shifting area weights | Fractional change of the mean |
|---|---:|---:|---:|---:|---:|---:|
| Alone | +4,037.73 | −5,292.50 | −1,254.77 | −0.69709 | ≈ 0 | −0.69709 |
| 8 mm gap | +5,276.80 | −4,440.14 | +836.66 | +0.46481 | +0.00191 | +0.46671 |
| 9 mm gap | +5,022.78 | −4,572.55 | +450.23 | +0.25013 | +0.00138 | +0.25150 |

*The first three columns integrate local vorticity rates over starting area in mm²/s². The last three are fractional rates in s⁻¹. The isolated weighting correction is indistinguishable from zero. The uncertainty in each reconstructed mean rate is below 0.00028 s⁻¹.*

At 9 mm the gains exceed the losses by **450.23 mm²/s²**. That sum uses the initial area of each piece. The shrinking pieces contribute **−1,705.00 mm²/s²** more to the change in circulation, leaving a net loss of **1,254.77 mm²/s²**. The mean still rises because the total marked area falls faster in proportion. The small correction in the table includes the effect of dividing by that changing total area.

## Does the choice of marking matter?

| Starting circulation marked | Area alone | Area at 8 mm | Area at 9 mm | Swirl alone | Swirl at 8 mm | Swirl at 9 mm |
|---|---:|---:|---:|---:|---:|---:|
| 25% | 43.991% | 51.507% | 50.179% | 43.672% | 51.530% | 50.139% |
| **50%** | **46.543%** | **51.665%** | **50.777%** | **45.984%** | **51.641%** | **50.655%** |
| 75% | 48.310% | 52.239% | 51.592% | 47.312% | 52.005% | 51.209% |

Both shares exceed half at both gaps for every marking. Both fall below half in isolation. The closest call is the inner quarter at 9 mm. The gaining side carries **50.139%** of that quarter's circulation, with numerical uncertainty below **0.0047 percentage points**. The difference between the two shares for the inner quarter at 8 mm is unresolved. All decisions use the [quarter-signal rule](r291/PROTOCOL.md).

## What this tells us about tightening

Both pairs have a narrow majority gaining rotation. Yet the [area needed to hold the original half-circulation](RING_CONTOUR.md) starts shrinking only at 8 mm. A majority gaining rotation cannot establish that the core tightens.

We checked both sides with independent spatial derivatives and two ways of integrating across the section. The sensitivities cover the numerical measurement in this free-space, constant-density model at release. They exclude variations in the actual launch. The two rings have different release fields at different gaps. These percentages describe a section at one instant. They cannot measure a volume fraction, identify the same parcels between releases or show how long any increase lasts.

The [two principal widths](RING_WIDTH.md) start changing in opposite directions at both gaps, for both the marked region and the contour enclosing fixed circulation. A smaller section can still widen along one axis.

[Shares and decisions](r346/shares.csv) · [Signed budgets](r346/budgets.csv) · [Dividing lines and rims](r346/curves.json) · [Direct checks](r346/checks.csv) · [Uncertainty](r346/uncertainty.csv) · [Controls](r346/controls.json) · [Method and replay](r346/REPLAY.md) · [Next calculation](../../SESSION_HANDOFF.md#next-task)
