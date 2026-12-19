# Reproduce the pressure reference for cell averages

[Scientific R325](../WATER_AVERAGES.md) is request R347. Follow the [R324 replay](../r324/REPLAY.md) and its prerequisites first. Run the R308 and R309 blocks in the same shell, then through R324 in order. Stop at a failed prerequisite or independent control, unresolved contradiction or resource limit. The [driver](../../../physics_first/water_averages_check.py) checks the [plan](PLAN.md), earlier source and evidence digests. It does not launch the prerequisite runs.

On PC/WSL2 daisy the water environment used Python 3.12.16 with NumPy 2.5.5, SciPy 1.17.1 and CoolProp 7.2.0. System Python 3.14.4 with Matplotlib 3.10.7 generated the figure. Byte comparisons depend on the environment. Set scipy to an empty string if the water environment includes SciPy. Use ignored disk space because /tmp is nearly full. Run from the repository root.

For subsequent replays R348 added [completion checks](../r326/REPLAY.md#keeping-the-completion-record) around the original commands. A transient user service keeps the calculation and timers together independently of the terminal. If the client disconnects, inspect the printed unit and directory. A missing result is inconclusive. Do not start another copy. The R347 record below preserves the original timing gap.

```bash
set -eu
scratch=$(mktemp -d "$PWD/.r325.XXXXXXXX.out")
export TMPDIR="$scratch"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
scipy="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
unit="water-${scratch##*/}.service"
echo "$unit $scratch"
systemd-run --user --wait --unit="$unit" --working-directory="$PWD" \
  --setenv=PYTHONPATH="$scipy" --setenv=WATER_PYTHON="$wp" \
  /bin/bash physics_first/replay_water.sh r325 "$scratch/run"
grep -Fx 'verified 0' "$scratch/run/result"
```

For a foreground shell with GNU time and timeout and no user service, substitute `PYTHONPATH="$scipy" WATER_PYTHON="$wp" bash physics_first/replay_water.sh r325 "$scratch/run"` for the systemd-run command. Keep that shell connected and check the same result file.

## Phase convention

In [phases.csv](phases.csv) the n rows for each spacing give all distinct phases. At array location [j,i] read phase (i+2j) mod n. Each phase occurs n times in the square. The columns rho, I, rho_rate and I_rate are the volume means and exact translation rates of density and shifted internal energy density in SI units. T_recovered is in K. Bias and leading_bias are in Pa. Rate, leading_rate and R320_volume are in Pa/s. R320_volume comes directly from the [point-state archive](../r320/rates.npz) after checking its full two-dimensional indexing. Extra digits allow recomputation of differences.

In [controls.json](controls.json) counts and indices refer to phases. Multiply counts by n for cells. Each gap field is measured minus predicted. Relative gaps divide the RMS of that field by the measured RMS. Orders use base-two logarithms of successive RMS ratios. A null marks the first grid or an unresolved order. Phase comparison uses the ratio of the two RMS rates, with the cell-average reference in the numerator. The signed point and mean rates never enter one pressure budget.

## Integrals over one square

The [reference](../../../physics_first/water_averages.py) uses z = (δx + 2δy)/h. For any scalar field F define bₖ and mₖ by integrating F and qF respectively at phase 2π(k+q)/n over −1/2 ≤ q ≤ 1/2. The distribution of z in a square is the convolution of two uniform densities with widths one and two. Its height is 1/2 on the central bin and (3/2 − |z|)/2 on the outer bins. The three integrals therefore give

```text
square mean = bₖ/2 + (bₖ₋₁ + bₖ₊₁)/4 + (mₖ₋₁ − mₖ₊₁)/2
right mean  = (bₖ + bₖ₊₁)/2          top mean = bₖ₊₁
left mean   = (bₖ₋₁ + bₖ)/2          bottom mean = bₖ₋₁
rate        = [u(left − right) + v(bottom − top)]/h.
```

The positive x face spans two bins and the positive y face spans one. The integration uses eight Gauss–Legendre nodes per bin with binary64 nodes and normalized weights converted to decimal. Even symmetry allows reflection of the samples. Evaluate the [R320 liquid isobar](../../../physics_first/water_isobar.py) afresh at those temperatures. This computes the continuum integrals to the checked numerical precision. No face reconstruction enters.

For a separate check expand the saved R320 table in cosine modes, giving the constant and Nyquist coefficients their single weights. For mode m multiply the amplitude by sinc(πm/n) sinc(2πm/n), where sinc(x) = sin(x)/x. Taking each partial derivative before multiplying by the negative velocity component gives a second pair of rates. Compare each mean and both directional and total rates. The [tests](../../../tests/test_water_averages.py) independently check the face integrals, Fourier normalization, boundaries and velocity reversal. A constant input and G = 3r + 5 and 3r + 5 − 2r² use the manufactured pressure p₀ + I − G(r). With r = 4 + cos θ and Aₘ the sinc product, the quadratic bias is −2 times

```text
Var(r) = (1 + A₂ cos 2θ)/2 − (A₁ cos θ)².
```

Its rate is −2ω(A₂ − A₁²) sin 2θ. The affine case gives zero. For both conserved scalars each outgoing face transfer is independently deposited into the neighboring cell, including both periodic seams. Adding physical kinetic energy and constant pressure work to the energy transport and removing the kinetic rate must recover the direct internal energy rate.

## Inversion and derivatives

At the measured mean density R solve e(R,T) = e₀ + J/R using the [R293 decimal Helmholtz expression](../../../physics_first/liquid_helmholtz_check.py). For specific Helmholtz energy f use p = R² fᵣ and e = f − T f_T. Evaluate local derivatives with the [R322 Taylor arithmetic](../../../physics_first/isobar_curvature.py), using the midpoints of its derivative intervals. Require positive isothermal stiffness and heat capacity. A second density-energy inversion with HEOS checks the liquid phase and compares temperature, pressure, its two derivatives and rate. The two implementations share the same water parameters. The HEOS pressure residual never enters a transport.

For the leading calculation at the centers, [R324's chain rule](../../../physics_first/smooth_isobar.py) gives a = T′, b = T″, G″ and G‴ along the isobar. Use r_θ = −2 sin θ/a, r_θθ = (−2 cos θ − b r_θ²)/a. Differentiate B = r fᵣT / (−T f_TT) along the curve with ∂ᵣ + a ∂T. For the separate directional check, perturb the harmonic means in both directions along their independently differentiated rates and invert pressure again. Divide the pressure difference by twice the perturbation parameter. These are thermodynamic probes at one instant. There is no integration in time.

## Arithmetic check before measurement

The first run of the SquareTests and LiquidTests classes reached the uniform-liquid check and raised a TypeError. The shared NumPy maximum reduction on a scalar Decimal tried to call Decimal.max without its second operand. No wave measurement had started. The local comparison now subtracts Decimal scalars before converting their difference to float. A regression checks that differences of 10⁻²¹ against a baseline of 10¹⁰ survive and that a discrepancy at the strict limit is rejected. All 18 initial checks passed before the wave measurement. The plan and thresholds were unchanged.

## Precision and scope

There are 1,792 distinct quadrature solves across the three runs counted by grid, 129 center checks and 227 distinct mean-state inversions counted by grid. Reflection gives the other half of each wave. The largest discrepancies over all three grids were as follows.

| Check | Maximum absolute difference, rounded up |
|---|---:|
| Manufactured pressure, rate and density checks | 4.25 × 10⁻¹⁷ |
| Decimal center inversion against 101325 Pa | 4.11 × 10⁻²³ Pa |
| Mean density, Gauss against Fourier | 3.12 × 10⁻¹⁹ kg/m³ |
| Mean internal energy density | 5.75 × 10⁻¹² J/m³ |
| Total density rate | 8.28 × 10⁻¹⁸ kg/m³/s |
| Total internal energy rate | 1.80 × 10⁻¹⁰ W/m³ |
| Mean-state inversion residual in specific energy | 8.08 × 10⁻²⁶ J/kg |
| Inferred pressure against Fourier inversion | 6.34 × 10⁻¹⁴ Pa |
| Rate against symmetric directional inversions | 1.01 × 10⁻¹² Pa/s |
| HEOS temperature and pressure | 2.10 × 10⁻¹¹ K and 0.000130 Pa |
| HEOS pressure derivatives at fixed e and fixed density, relative | 8.17 × 10⁻¹³ and 1.04 × 10⁻¹¹ |
| HEOS rate on the same mean inputs | 5.97 × 10⁻⁵ Pa/s |

The derivative check uses all distinct phases. Separate spectral differentiation of the archived inferred pressure and of its leading term reproduced the respective rates within the 10⁻⁵ Pa/s limit. Changing the specific energy datum by 65536 J/kg changed the decimal pressure by zero at working precision and the rate by at most 2 × 10⁻⁴⁹ Pa/s. Velocity reversal changed only the signs of the rates. The largest absolute discrepancy in local transfers, the kinetic split and periodic sums was at most 10⁻⁴⁶ in SI units.

For signs, classify magnitudes up to 10⁻⁷ Pa and 10⁻⁵ Pa/s as unresolved on the decimal calculation and 10⁻⁶ Pa/s for R320. The HEOS comparison uses separate limits because it involves absolute density-energy inversion in binary64. The two quadrature methods are convergence checks. The decimal working precision and discrepancies are not certified intervals or estimates of the uncertainty in actual water properties.

All 390 prerequisite tests and 21 [new tests](../../../tests/test_water_averages.py) passed. All 59 earlier outputs matched byte for byte, comparing the R324 JSON uncompressed. The initial new driver finished successfully in 144.97 s with peak RSS 139808 KiB. [Timing records](resources.txt) include the initial test error, corrected run and a gap in replay monitoring. The repeat shell exited 143 while the existing 420 s timeout and driver were still active. Its elapsed and peak counters and driver exit status are unavailable. After both processes finished, the saved repeat CSV and JSON matched the original files byte for byte. Plotting from those repeat files under the same limits reproduced the figure byte for byte. No second repeat or time integration ran.
