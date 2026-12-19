# Why did a tiny change in density move the pressure by 12.39 µPa?

**Scientific R330 · Request R353 · 18 December 2026**

**The density rounded to the neighboring number. The library then returned slightly different pressure and energy derivatives.** The largest contribution came from the derivative of pressure with respect to temperature. At two positions in the wave, its change alone contributed −12.24 µPa. Rounding during the final temperature and pressure calculation accounted for less than 0.001 µPa.

**The [R329 pressure check](r329/failure.txt) still fails.** At phases 62 and 66 the repacked pressure was **12.390083 µPa lower** than the direct reading. The limit was 10 µPa. All 126 other phases were within 7.323 µPa. Using the same two sets of inputs with high precision changed the result by only **−0.017012 µPa** at the failing pair. The precision of the derivative evaluation matters far more here than the change a smooth water model predicts from rounding the inputs.

![Two downward spikes cross the lower limit. At both, the direct density rounds up and the repacked density rounds down at a tie. The pressure errors have opposite signs.](r330/pressure.png)

[Fixed plan](r330/PLAN.md) · [All 128 signed comparisons](r330/phases.csv) · [Checks and single-input changes](r330/controls.json) · [Reproduction](r330/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## Two phases share one pair of readings

Take one instant of the [translating water wave](WATER_AVERAGES.md) on a 128 × 128 grid. The physical pressure is 101325 Pa everywhere. The solver estimates a pressure change from the density and energy stored in each cell. Here the two ways of supplying those quantities represent the same cell. All pressure readings below are increments from 101325 Pa.

The phase of cell (i,j) is k = (i + 2j) mod 128. Each phase occurs in 128 cells. The two violations are reflections about the coldest phase, 64. They represent **one distinct pair of input states** repeated in 256 cells. The direct route rounds the density and specific energy increments after subtraction in decimal arithmetic. The repacked route rounds absolute values and references to binary64 before subtracting. Both use the [unchanged midpoint formula](WATER_MIDPOINT.md#two-sources-of-error-in-the-midpoint-formula).

| At either failing phase | Direct | Repacked |
|:---|---:|---:|
| Density increment (kg/m³) | 0.38951654074038183 | 0.3895165407403738 |
| Internal energy increment (J/kg) | −8325.05799037923 | −8325.057990379224 |
| Midpoint density (kg/m³) | 998.4019087382986 | 998.4019087382985 |
| Midpoint temperature (K) | 292.1548004525937 | 292.1548004525937 |
| Solver pressure (Pa) | −54.173731518909335 | −54.17374390899204 |
| Decimal formula on that exact binary input (Pa) | −54.17373601120458 | −54.17373602821619 |
| Solver minus decimal (µPa) | +4.492295 | −7.880776 |

Both individual errors are smaller than 10 µPa. Their opposite signs make the difference larger. The decimal formula here evaluates the midpoint approximation. A [full liquid inversion](WATER_FORCE.md) answers a different question about what pressure the cell means imply.

## Why density selected the other number

The density increment changed by −8.04912 × 10⁻¹⁵ kg/m³. The solver adds half that increment to its own ambient density. At about 998.4 kg/m³ the spacing of two adjacent binary64 numbers is 2⁻⁴³ kg/m³, or 1.1368683772161603 × 10⁻¹³ kg/m³. A change well below that spacing can cross a rounding boundary.

Measure from the lower of the two possible midpoint densities, in units of this spacing. The [exact rational calculation](../../tests/test_water_repacking_archive.py) places the direct sum at **2193/4096 ≈ 0.5354**, which rounds up. The repacked sum is **exactly 1/2**. The lower number has an even last bit, so the tie rounds down. The two temperatures are bitwise identical.

Changing only the density input changed pressure by **−1.23906648 × 10⁻⁵ Pa**. Changing only the energy input gave **+5.82077 × 10⁻¹⁰ Pa**. Either order gave those same two contributions. On the whole grid the rounded midpoint density changed at 36 phases, temperature alone at two, and neither at 90. A change of midpoint does not by itself predict a failure.

## How the pressure changed

The relevant pressure is a small remainder. On the direct route the two terms in the [solver](../../physics_first/liquid_imex.py) are approximately **+847329.2253 Pa** and **−847383.3990 Pa**. The computed temperature change multiplying the second pressure derivative is about −1.98936 K. Switching midpoint densities changed the library's pressure derivative at fixed density, p_T, by +6.15441 × 10⁻⁶ Pa/K on a value near 425958 Pa/K. Multiplying that change by almost −2 K explains most of the discrepancy.

The first calculation below separates smooth effects from arithmetic. Read every entry as repacked minus direct. At each exact binary input we evaluated the decimal differential both at its ideal tangent midpoint and at the actual density and temperature sent to the library. This allows a comparison of the two derivative implementations **at identical coordinates**.

| Contribution at phase 62 or 66 | Change (Pa) |
|:---|---:|
| Density input at fixed decimal derivatives | −1.76123423 × 10⁻⁸ |
| Energy input at fixed decimal derivatives | +5.58710130 × 10⁻¹⁰ |
| Smooth change of the decimal differential | +4.20220173 × 10⁻¹¹ |
| Additional effect of the actual solver midpoint and reference | +1.89661474 × 10⁻⁹ |
| Difference in derivative evaluation at those coordinates | **−1.23750473 × 10⁻⁵** |
| Rounding in the final temperature and pressure arithmetic | +7.96122616 × 10⁻¹¹ |
| **Measured sum** | **−1.23900827 × 10⁻⁵** |

A second calculation replaced the two inputs first, then the four returned derivatives in this order. Their pressure contributions were **+0.753283 µPa** from p_ρ at fixed T, **−12.243327 µPa** from p_T at fixed density, **+0.080214 µPa** from e_ρ at fixed T and **−0.963278 µPa** from heat capacity cᵥ. These numbers include the change of derivative location. They offer a second breakdown of the same difference and should not be added to the first table. The split of products depends on the replacement order.

Both sums closed within 4 × 10⁻⁵⁰ Pa before rounding for storage. The independent density and energy form of the library differential reproduced the change within 7 × 10⁻¹⁰ Pa. Scalar calls, fresh states, reversed calls, batch order and reflection agreed bit for bit. The [controls](r330/REPLAY.md#independent-checks) locate the sensitivity in the returned derivatives. They do not identify a particular operation inside CoolProp.

## What can be trusted

On these 65 distinct means, the decimal midpoint calculation agreed across precisions within 1.23 × 10⁻¹⁸ Pa. Its sensitivity to repacking was at most 2.42 × 10⁻⁷ Pa over all phases. The direct solver agreed with its own exact-input decimal reference within 5.62 × 10⁻⁶ Pa and the repacked solver within 7.89 × 10⁻⁶ Pa. These are measured errors for this grid and environment. They give no guarantee for another grid or for a difference between two solver readings.

Keep the decimal pressure as a reference for studying the approximation. Keep the [R328 full inversion](WATER_FORCE.md), [volume baseline](WATER_ENERGY.md) and [R323 rejection](ISOBAR_MOMENTS.md). The production routine remains unqualified for this repacking test. Before resuming the force comparison, [test a separate calculation of the four derivatives](../../SESSION_HANDOFF.md#next-task) while keeping the binary inputs, tangent locations, final arithmetic and limits fixed. The original failure remains a required control. No new force, circulation or finer-grid measurement was made.
