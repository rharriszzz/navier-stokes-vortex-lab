# Does a finer grid remove the extra pressure force?

**Scientific R332 · Request R355 · 19 December 2026**

**No.** On the finest grid the midpoint pressure formula added **5.680 m/s² RMS** of false acceleration. The estimate from point values alone was **5.684 m/s²**. Even without that estimate, the pressure difference between the hot and cold ends of the wave puts a lower bound of **4.82 m/s²** on the limiting RMS acceleration.

The water should translate at constant velocity. At one vertical face the full inversion gave a downward acceleration of 1.496 m/s². The midpoint formula added 7.271 m/s² upward, leaving **5.775 m/s² upward**. This is face position 96 in the bottom panel, the face between cells at phases 95 and 97. Both pressure calculations used the same amounts of water and energy in those cells.

![Three grid comparisons and a vertical face profile. Full inversion acceleration decreases toward zero, while the midpoint contribution stays near 5.68 m/s². Curl decreases for both. At position 96 the midpoint contribution reverses the sign.](r332/pressure.png)

[Fixed plan](r332/PLAN.md) · [Signed profiles](r332/phases.csv) · [Measurements and checks](r332/controls.json) · [Reproduction](r332/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## Two reasons for a false force

Water in a periodic 10 cm square moves at 62.5 mm/s to the right and 31.25 mm/s upward. Temperature varies from 18 to 22 °C and physical pressure is 101325 Pa everywhere. At this instant, with viscosity and heat conduction omitted, the physical pressure force and acceleration are zero.

1. **Averaging.** Even full liquid inversion treats a cell as uniform. The [exact mean density and energy](WATER_AVERAGES.md) then give a pressure that is too low. Smaller cells contain less variation. Halving the spacing reduced the resulting acceleration about fourfold.
2. **Approximating the inversion.** The [midpoint formula](WATER_MIDPOINT.md#two-sources-of-error-in-the-midpoint-formula) samples the pressure differential once between ambient water at 20 °C and the cell state. It estimates the temperature at that sample. Making the cells smaller still leaves the hottest and coldest water about two degrees from ambient. The approximation error varies across the wave, so it creates its own pressure gradient.

Use the same shifted internal energy per volume J and density R throughout. Remove the exact kinetic energy R|**w**|²/2 before forming the specific energy increment J/R. On each positive face take the left pressure minus the right pressure, divide by spacing h for force per volume, then divide by the mean adjacent density for acceleration. The full and midpoint pressures are relative to ambient. **Added** means midpoint minus full at each cell, face or loop. Horizontal and vertical components occupy different faces. Combine their mean squares to calculate overall RMS.

| Grid | Spacing (mm) | Full (m/s²) | Added (m/s²) | Midpoint total (m/s²) | Added order | Total order |
|---:|---:|---:|---:|---:|---:|---:|
| 64² | 1.5625 | 18.553790 | 5.611847 | 19.259293 | — | — |
| 128² | 0.78125 | 4.671912 | 5.666103 | 7.259003 | −0.014 | 1.408 |
| 256² | 0.390625 | 1.170078 | 5.679770 | 5.772096 | −0.003 | 0.331 |

Each order is log₂ of the previous RMS divided by the new RMS. The small negative orders mean the added acceleration is approaching its limit from below. The total still falls because the averaging error is shrinking.

## Where the two contributions cancel

At each face write the full acceleration as a and the added acceleration as b. The mean square of the total contains **2 mean(ab)** as well as the two separate mean squares. The table sums this cross term over the two directions in m²/s⁴. Sign counts use one copy of each face phase in each direction. Every phase occurs n times on the n × n square.

| Grid | Reinforce | Oppose | Unresolved | Full sign reversed by total | Cross term |
|---:|---:|---:|---:|---:|---:|
| 64² | 64 | 62 | 2 | 0 | −4.81556 |
| 128² | 128 | 126 | 2 | 76 | −1.23836 |
| 256² | 258 | 252 | 2 | 234 | −0.31178 |

On 256² cells the midpoint formula reversed 118 horizontal and 116 vertical accelerations relative to full inversion. Both unresolved faces join cells symmetric about a temperature extremum. Reversal compares two numerical errors. There is no physical direction to recover here.

## A bound independent of the grid study

Take the [R320 point states](WATER_TRANSLATION.md#separating-pressure-recovery-from-transport) separately. With the decimal formula, the hot and cold pressure errors are +53.12186 and −54.56206 Pa. Let q be this error along one horizontal wavelength L. Its total variation is at least twice the endpoint difference Δq = 107.68392 Pa because it must return to the starting value. The RMS of the slope is at least its mean absolute value. The wave varies twice as fast in y as in x, giving a factor √5 for the combined acceleration. Using the [density ceiling](r322/REPLAY.md#checking-the-continuous-isobar) gives

    limiting RMS acceleration ≥ 2√5 Δq / (998.7 L) = 4.82204 m/s².

This bound uses the fixed temperature amplitude and smooth spatial limit. It requires no fit to the three measured grids.

## Why the turning error shrinks

Take a counterclockwise walk around four neighboring cell centers. The pressure jumps telescope. After division by each edge's own density the [acceleration integral](WATER_FORCE.md#why-the-two-loops-differ) can be nonzero. It gives the instantaneous circulation rate. Dividing by h² gives the curl of acceleration. The continuous density and pressure gradients on this single wave are parallel, so the limiting acceleration can be large and still have zero curl.

With phase θ = 2π(x + 2y)/L, t = 2πh/L and point density r, the [fixed prediction](WATER_MIDPOINT.md#what-the-smooth-expansion-predicts) uses the point error q. At a face, the leading acceleration is −m(2π/L)q′/r with m = 1, 2 in x, y. At a loop center the leading circulation rate is t⁴ C′/2 with C = (q′r″ − q″r′)/r² + q′(r′)²/r³. Primes are phase derivatives. The two powers lost on dividing by h² predict second-order curl.

| Grid | Added circulation rate RMS (10⁻¹² m²/s²) | Order | Full curl | Added curl | Midpoint curl | Added curl order |
|---:|---:|---:|---:|---:|---:|---:|
| 64² | 3045.687 | — | 2195.628 | 1247.513 | 2453.719 | — |
| 128² | 193.246 | 3.978 | 138.482 | 316.614 | 337.179 | 1.978 |
| 256² | 12.123 | 3.995 | 8.675 | 79.452 | 79.358 | 1.995 |

Curl columns give RMS in 10⁻⁶ s⁻². The finest added curl ranges from −90.699 to +158.874 in those units, with 84 positive and 172 negative phases. Of 256 loops, 124 switched direction between full and midpoint. All loop signs were resolved. The net force, kinetic work and sum of circulation rates vanished to roundoff on each periodic square.

### Agreement with the point prediction

Subtract the predicted value at each matching face or loop **before** taking RMS. Percentages divide that gap by the measured RMS for the indicated field.

| Grid | Added acceleration gap (m/s²) | Added acceleration gap (%) | Added curl gap (%) | Total acceleration gap (%) | Total curl gap (%) |
|---:|---:|---:|---:|---:|---:|
| 64² | 0.080718 | 1.4383 | 2.0297 | 96.35 | 89.54 |
| 128² | 0.020290 | 0.3581 | 0.5033 | 64.37 | 41.10 |
| 256² | 0.005080 | 0.0894 | 0.1256 | 20.27 | 10.94 |

Both **added** fields met the 1% criterion on 256². The horizontal and vertical acceleration gaps were 0.0512% and 0.0967%. Every resolved added sign agreed with the prediction. Four vertical comparisons per grid were unresolved. The total still contains the full inversion error. Similar RMS magnitudes for added and total acceleration hide a 20% discrepancy between the total profile and the point prediction.

## What the pressure checks establish

The [production routine still fails](r329/failure.txt). At 128² phases 62 and 66, rounding absolute density and energy before subtraction changed pressure by −12.390083 µPa against a strict 10 µPa limit. We replayed the [diagnosis](WATER_REPACKING.md) and [independent derivative calculation](WATER_DERIVATIVES.md), then used the latter as an offline check before measuring each grid. The new 128² pressure table matched R331 bit for bit.

All 448 phase checks passed offline. The largest change between input routes was 0.2435 µPa or less. On 256², using either offline binary reading in place of the unrounded decimal approximation changed a face acceleration by at most 6.12 × 10⁻⁷ m/s². No resolved sign changed from rounding on any grid. The [signed data](r332/phases.csv) keep those numerical effects separate from the approximation itself.

**Keep full inversion as the reference.** Refining space alone cannot remove the midpoint force on this wave. The [volume baseline](WATER_ENERGY.md) and [R323 rejection](ISOBAR_MOMENTS.md) stand. The production solver is unchanged. These are initial rates only. We have no time evolution or stability result. The [R333 comparison](WATER_ATTRIBUTION.md) found that the estimated temperature partly cancels the larger error from sampling the pressure differential only once. [Next task](../../SESSION_HANDOFF.md#next-task)
