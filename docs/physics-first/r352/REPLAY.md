# Testing a correction fixed by one release

[Report and figure](../RING_CALIBRATION.md) · [Preset rules](PLAN.md) · [Inputs](inputs.sha256) · [Far sections](../../../physics_first/ring_far.py) · [Calibration](../../../physics_first/ring_calibration.py) · [Plot](../../../physics_first/plot_ring_calibration.py) · [Resources and hashes](resources.txt)

## What changes across the nine releases

Read the [original rows](../ring-experiment/sensitivity.csv) in order. Each specifies the gap g, Gaussian core scale a, circulation Γ of each ring and tilt α of each ring. Take R = 15 mm and ν = 1.0034 × 10⁻⁶ m²/s throughout. The level contour on each cut encloses f Γ, with f = 0.50 primary and 0.25 and 0.75 as controls. For example, when Γ falls by 10%, the primary target falls from 1,800 to 1,620 mm²/s. Use the [R349 rates and sensitivities](../r349/rates.csv) for the facing section. Only the two far-side fields per row, paired and isolated, need new measurements.

## Why the far side stays separate

Set c = cos α, s = sin α and S = g/2 + Rc. The centers are (±S,0,0). At the left far point Q = (−g/2−2Rc,0,Rs) take the signed normal −ŷ. In y = 0 the two relevant cylindrical radii are

    ρL = −(S+x)c + sz                 ρR = (S−x)c − sz.

At Q these equal R and gc + R(3c²−s²). Each changes by at most the distance moved. Within 1.44a of Q the minimum right radius exceeds the maximum left radius, both are positive and x remains negative. The closest point of the right circle is therefore its facing point (g/2,0,−Rs). Both source loops contribute positive normal vorticity. The distances from Q to the right facing point in units of a and the bound on the logarithmic Bessel slope are

    D = hypot(g+2Rc, 2Rs)/a           k = 1/(R/a−1.44).

At distances ≤ b from Q in these units the squared distance to the partner minus that to Q is at least D²−2Db. The scaled Bessel factor decreases with radius by the [R338 bound](../r338/REPLAY.md#why-each-radius-is-unique-here). This makes p(b) = exp(−D²+2Db) an upper bound for the partner's vorticity relative to the left ring's. The calculation retains the partner's velocity, velocity gradient and diffusion.

Normalize by the isolated line vorticity w₀. Along a ray from either origin within 0.04a of Q the left contribution inside t = 0.30 exceeds exp(−0.34²−0.34k). At t = 1.40 the sum is bounded above by exp(−1.36²+1.44k)(1+p(1.44)). On each interval [l,h] = [0.30,1] or [1,1.40], put b = h+0.04. The left logarithmic derivative is bounded above by −2(l−0.04)+k and the absolute right logarithmic derivative by 2(D+b)+k. Thus the scaled descent satisfies

    −∂ₜw/w₀ ≥ exp(−b²−kb) [2(l−0.04)−k−p(b)(2(D+b)+k)].

The bounds in [controls.json](controls.json) certify one crossing per ray for every level from 0.21 to 0.81 times w₀. The outer low ring separates this component. Dropping the positive partner leaves the inner lower bound intact and improves the other bounds. Positive w and regular crossings give strictly decreasing enclosed flux. Both endpoint fluxes bracket each requested target numerically.

## Measurements and controls

Use the [R351 half turn](../r351/REPLAY.md#orientation) on both loops, axes and basis to take −ŷ to +ŷ while fixing the drift vector. The [geometry tests](../../../tests/test_ring_far.py) verify the stationary maximum for three source counts and compare off-plane vector fields, gradients and full Laplacian to the laboratory field. In the lab verify each fine signed level, oriented area, circulation and integrated normal strain. The rotation changes the coordinate stored as frame_x_max_mm. Use lab_x_max_mm for separation from x = 0.

With λ the contour level, w the signed vorticity, and A the enclosed area, the [moving contour](../r339/REPLAY.md#moving-the-boundary) satisfies

    b = w ∂ᵧuᵧ − u · ∇w + ν Δw
    Ȧ = −∫ b dA / λ = −∫ ∂ᵧuᵧ dA − ν ∫ Δw dA / λ.

The second form follows from incompressibility, symmetry and w = λ at the rim. Use the full Cartesian Laplacian. Check the interior integral independently by [differentiating the circulation loop](../r339/REPLAY.md#independent-change-of-the-circulation-loop), including the motion of the line element. These routes share the contour and velocity kernel. Repeat with the rigid shift (0.25,0,−0.125) m/s. Use the straight diffusing Gaussian area rate −4πν log(1−f) at all five distinct (a, Γ). At fixed geometry the division by λ leaves the flow contribution proportional to Γ and the viscous term unchanged. Check both strength changes against this [scaling](../r349/REPLAY.md#scaling-and-numerical-sensitivity).

[Budgets](budgets.csv) contains two origins and eleven settings per determination. Use 49 ray bisections. Vary sources 128/256/512, Gauss nodes 8/12/16, angles 32/64/128, level tolerances relative to w₀ of 10⁻⁵/10⁻⁹/10⁻¹⁴ and difference spacings a/32, a/64 and a/128 one at a time. Flux and loop use m²/s. Stretch, advection, diffusion and their loop counterparts use m²/s². Endpoint residuals are flux divided by Γ minus f.

[Uncertainty](uncertainty.csv) stores the floor, drift discrepancy, independent discrepancy and absolute last change on each refinement axis. Use the moving loop for the offset change. For total area rate add the two split discrepancies and loop shape discrepancy without cancellation. Use the larger sum over origins plus the absolute change between origins. [Far rates](far.csv) use the peak origin for central values.

## What counts as improvement

[Sides](sides.csv) uses the [R351 signed differences](../r351/REPLAY.md#signed-comparisons) for total area, flow and viscosity. Let F and B be the paired facing and far rates and I and J their isolated controls. Then

    E = F−I                 C = F−B
    U = C−E = I−B = (I−J)−(B−J).

Check the two direct expressions, both moving-loop estimates of I−B, the archived effect and the two R351 releases. Add both errors at each subtraction, even the repeated F in U. Determine K from E/C in the archived **8 mm, 50%, total** row of [R351](../r351/comparison.csv) before reading the new estimates. The [comparison](comparison.csv) applies this same K to each total contrast. It records the corrected estimate KC, signed errors U and V = KC−E and gain G = |U|−|V| in mm²/s. Percentages are relative to signed E. For E < 0 a negative percentage means too little slowing.

When C is resolved, squaring |KC−E| < |C−E| gives

    (K−1)(K−(2E/C−1)) < 0.

The correction improves the central estimate strictly between those two boundaries, in either order. The column other_boundary gives the second endpoint. These are diagnostics. The decision uses G with uncertainty. No additional factors are fitted.

Start with the numerical error on each E and C. Carry the lowest and highest corners through division and multiplication, rounding arithmetic bounds outward by one floating-point step. For differences subtract the opposing endpoints. The smallest absolute value is zero if an interval covers zero. Use the larger distance from the central estimate to either endpoint as the error. A denominator or sign is resolved only when this error is strictly below a quarter of the magnitude. Positive resolved G means improvement, negative means degradation. A smaller error can have unresolved sign. The nominal 50% row checks calibration, the other nominal rows test fraction changes only and the eight remaining releases test transfer. The [unit tests](../../../tests/test_ring_calibration.py) cover all decisions and the [archive tests](../../../tests/test_ring_calibration_archive.py) reconstruct the bounds using the measured signs.

## Observed checks

The smallest clearance from the midplane exceeded 25.69 mm. Across all nine preparations the partner bound was below 2.08 × 10⁻¹⁰³, the inner bound exceeded 0.836, the outer bound was below 0.206 and the two descent bounds exceeded 0.093 and 0.166. Fine endpoint margins exceeded 0.040 Γ. The least measured scaled descent exceeded 0.587 and the least −λF′/Γ exceeded 0.249.

| Maximum absolute discrepancy across 108 fine determinations | Upper bound |
|---|---:|
| Either circulation from target, divided by Γ | 1.56 × 10⁻¹⁵ |
| Rim residual divided by w₀ | 3.39 × 10⁻¹⁵ |
| Relative difference of circulation slopes | 5.40 × 10⁻⁹ |
| Edge rate difference divided by λ, s⁻¹ | 9.10 × 10⁻⁷ |
| Loop versus interior area rate, mm²/s | 2.52 × 10⁻⁸ |
| Equivalent radius speed, mm/s | 3.23 × 10⁻⁹ |
| Level rate, s⁻² | 1.23 × 10⁻⁶ |
| Rigid drift effect on area rate, mm²/s | 3.97 × 10⁻¹² |
| Rigid drift effect on level rate, s⁻² | 4.96 × 10⁻⁸ |
| Laboratory strain integral versus flow term, mm²/s | 6.71 × 10⁻¹³ |

All 54 isolated comparisons with R349 and 24 far comparisons with R351 agreed within 1.20 × 10⁻¹² mm²/s in total area rate. All 24 strength checks agreed within 3.40 × 10⁻¹³ mm²/s for flow and 3.91 × 10⁻¹⁴ mm²/s for viscosity. The loop estimates of U agreed to 4.18 × 10⁻¹² mm²/s across all terms. None of the 27 far-side changes in the viscous term had a resolved sign.

The second equal-error boundary had a lower endpoint above 1.11955 on every row. The entire calibration interval lies between 1 and that lower endpoint. The largest numerical sensitivities of U, V and G were below 0.000082, 0.000298 and 0.000379 mm²/s respectively. The percentage uncertainties were below 0.00248 points raw and 0.00332 points corrected. These empirical sensitivities exclude model error.

## Reproduce from the repository root

Use the [recorded versions](resources.txt) and adjust interpreter and package paths for the local installation. Exact bytes can depend on platform. Use fresh disk scratch. Preserve partial output and stop on failure. Prior measurements require only hashes and tests.

```bash
set -euo pipefail
dir=$(mktemp -d "$PWD/.calibration.XXXXXXXX.out")
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
ulimit -v 1572864
for r in {339..351}; do
    archive=docs/physics-first/r$r
    sha256sum -c "$archive/inputs.sha256"
    grep -E '^[0-9a-f]{64}  ' "$archive/resources.txt" | sha256sum -c -
done
ev=docs/physics-first/r352
sha256sum -c "$ev/inputs.sha256"
prior=$(sed -n 's/^prior="\(.*\)"$/\1/p' docs/physics-first/r347/REPLAY.md)
prior="$prior tests.test_ring_width tests.test_ring_width_archive tests.test_ring_shape tests.test_ring_shape_archive tests.test_ring_sensitivity tests.test_ring_sensitivity_archive tests.test_ring_onset tests.test_ring_onset_archive tests.test_ring_sides tests.test_ring_sides_archive"
timeout 420 "$wp" -m unittest -v $prior
timeout 420 "$wp" -m unittest -v tests.test_ring_far tests.test_ring_calibration
/usr/bin/time -v -o "$dir/measure.time" timeout 420 "$wp" -u -m physics_first.ring_far "$dir/r352"
timeout 420 "$wp" -m physics_first.ring_calibration "$dir/r352"
for name in budgets.csv controls.json far.csv uncertainty.csv sides.csv comparison.csv; do
    cmp "$ev/$name" "$dir/r352/$name"
done
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_ring_calibration "$dir/r352" "$dir/calibration.png"
cmp "$ev/calibration.png" "$dir/calibration.png"
timeout 420 "$wp" -m unittest -v $prior tests.test_ring_far tests.test_ring_calibration tests.test_ring_calibration_archive
grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" | sha256sum -c -
```
