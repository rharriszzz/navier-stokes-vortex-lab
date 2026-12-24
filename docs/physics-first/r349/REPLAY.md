# Checking how the release affects the initial area rate

[Report and figure](../RING_SENSITIVITY.md) · [Preset checks](PLAN.md) · [Input hashes](inputs.sha256) · [Field and measurement](../../../physics_first/ring_sensitivity.py) · [Driver](../../../physics_first/ring_sensitivity_check.py) · [Tests](../../../tests/test_ring_sensitivity.py) · [Archive checks](../../../tests/test_ring_sensitivity_archive.py) · [Plot](../../../physics_first/plot_ring_sensitivity.py) · [Environment, timings and hashes](resources.txt)

## Nine releases and their controls

Read [sensitivity.csv](../ring-experiment/sensitivity.csv) in order. Each row sets the facing gap, Gaussian e-folding radius a, circulation Γ of each ring and tilt α of each ring from vertical. At fixed gap the centers lie at ±(gap/2 + R cos α) on the x axis. The radius R is 15 mm. The facing points are at (±gap/2, 0, −R sin α). Remove the right ring to get that row's isolated control. Keep the left ring in place. Use free space, constant density and ν = 1.0034 × 10⁻⁶ m²/s throughout. SI units apply unless stated otherwise.

Use [oriented Gaussian line sources](../../../physics_first/ring_strain.py) for velocity, Jacobian, vorticity and Laplacian. The derivative of each Gaussian adds the vector factor −2(x−X)/a² for gradient evaluation. The signed normal vorticity w = ωᵧ in the y = 0 plane is positive at the left peak. Locate the peak using the two in-plane gradient components and require a negative definite Hessian. Recompute the signed projected material rate ∂ᵧuᵧ + νΔw/w there and at the geometric line and four radial shoulders. Compare all six paired values with the archive. Separately difference u and the analytic Bessel field at the peak, including off-plane points. The peak controls give the six rates in order of line, peak, −0.75a, −0.5a, +0.5a and +0.75a. A fractional rate at a point has units s⁻¹.

## Why the closest release still separates

Let distances now be in units of the row's a. Set D = gap/a, c = 1/(R/a − 1.44). Both integration origins lie within 0.04 of the left facing point. Along any unit ray out to t = 1.40 the coordinate x remains negative. The left cylindrical radius ρ is at least R/a − 1.44. Its reflected counterpart is larger by −2x cos α. Each magnitude is proportional to

    exp(−d²) I₁ₑ(2Rρ/a)

where d is distance to the corresponding facing point and I₁ₑ(q) = exp(−q) I₁(q). The [R338 bound](../r338/REPLAY.md#why-each-radius-is-unique-here) gives a negative logarithmic Bessel slope of magnitude below 1/q. Therefore the derivative of the log Bessel factor along the ray has magnitude ≤ c. The reflected ring enters negatively with magnitude at most p(b) = exp(−D²+2Db) times the left contribution for b = t+0.04. In isolation the same bound holds with a vanishing partner.

Normalize w by the isolated geometric-line value w₀ for this row. Inside t ≤ 0.30 the field is at least exp(−0.34²−0.34c)(1−p(0.34)). At t = 1.40 the upper bound is exp(−1.36²+1.44c). For l ≤ t ≤ h and b = h+0.04, the left log derivative is at most −2(l−0.04)+c. The magnitude of the right log derivative is at most 2(D+b)+c. This proves the [lower bound on descent](PLAN.md#geometry-and-controls) wherever its bracket is positive. Splitting the interval at t = 1 keeps the stronger partner bound at the inner radii where descent would otherwise be hardest to certify.

Across the nine [geometry checks](controls.json), the inner lower bound exceeds 0.836, the outer upper bound is below 0.206 and the lower bound on descent exceeds 0.060 on both intervals. The whole search stays at least 0.62 mm short of the midpoint. Every level in [0.21, 0.81] w₀ therefore has a single regular crossing on each ray of this component. The enclosing low ring separates it from any distant superlevel sets. Positive w makes the enclosed flux strictly decreasing in level. The two numerical endpoint flux residuals have opposite signs for every requested target.

## Signed budgets and the two checks on circulation

Follow the [R339 derivation](../r339/REPLAY.md#moving-the-boundary). Each area S encloses exactly the selected target f Γ to the measured residual. Integrate over the component with w ≥ λ. Use 49 bisections per ray for each trial level, then a bracketed solve in λ/w₀. For Eulerian rate b and outward normal speed V,

    b = w ∂ᵧuᵧ − u · ∇w + ν Δw
    Ṡ = −∫ b dS / λ
    V = (b − λ̇) / |∇w|
    λ̇ = (∮ b ds/|∇w| − Ṡ) / ∮ ds/|∇w|

The first two terms of b give the signed flow contribution to Ṡ. The last gives the viscous part with all three second derivatives. The coarea weight on a ray of length r is r dθ/(−∂ᵣw). Compute the equivalent radius √(S/π) and its rate from the actual area.

Compare signed flux and ∮u·dl. Then [differentiate the velocity loop](../r339/REPLAY.md#independent-change-of-the-circulation-loop) with respect to the changing level, varying both the evaluation point and line element. The fixed-loop terms are ∮(u×ω)·dl and −ν∮curl ω·dl. Use the Bessel vorticity with the row's width and strength and fourth-order Cartesian differences for the independent rim derivatives. The code passes the divisor multiplied by 2 mm/a to the archived routine so its physical spacing is a/divisor. The independent calculation shares the rim and velocity kernel. It does not use the integrated interior rate.

[Budgets](budgets.csv) records 108 determinations with 11 settings each. In each group only one setting changes at a time. The two additional derivative spacings reuse the same interior and rim samples as the fine setting. Flux and loop are m²/s. Stretch, advection, diffusion, loop flow and loop diffusion are m²/s² before conversion to area rates. Level is s⁻¹, level rate s⁻². Low and high residuals are flux divided by Γ minus f at the two endpoint levels. The dimensionless condition number reported here is the sensitivity −λF′(λ)/Γ for signed flux F. Use [controls](controls.json) for each Γ, w₀ and a.

## Scaling and numerical sensitivity

At fixed geometry multiply Γ by k. Velocity and w scale by k, as do λ, the target flux and w₀. The same region then solves the new problem. Stretching and advection in the integrated budget scale by k², while the diffusion term scales by k. Dividing by λ gives **k times the flow area rate and an unchanged viscous area rate**. Independently recompute the two archived changes in Γ to check this identity. The [Gaussian control](PLAN.md#geometry-and-controls) uses the exact straight-column radius a√(−log(1−f)), level (1−f)Γ/(πa²) and area rate −4πν log(1−f). Repeat for all five distinct width and strength pairs.

[Uncertainty](uncertainty.csv) records the [R339 floors and refinement checks](../r339/PLAN.md#refinement-and-decision). Sum the floor, rigid drift discrepancy, independent discrepancy and five absolute middle-to-fine changes for each origin. For the derivative spacing use the loop result. For net area rate, add the two absolute split discrepancies and the difference of the loop shape derivative from the sum of its two area contributions. Divide this charge by 2π times the equivalent radius for the speed. Use the direct level-rate discrepancy for λ̇. For each split rate use its own discrepancy and the same drift allowance as for area. Take the larger sum and add the absolute shift between origins. [Rates](rates.csv) uses the peak origin for the central estimates. Differences are paired minus isolated at equal preparation and fraction, with errors added. Only claim a sign when the error is strictly less than a quarter of the magnitude. These numerical sensitivities cover the release calculation. They exclude physical preparation variability and time evolution.

## Observed numerical checks

The two endpoint residuals bracket every fine target by more than 0.039 Γ. The smallest sampled normalized descent exceeded 0.586 and the least −λF′/Γ exceeded 0.247. The largest absolute difference from a target was below 2.2 × 10⁻¹⁵ Γ. The two circulation measurements agreed to 1.4 × 10⁻¹⁵ Γ. Peak rate sensitivities for the pairs were below 0.000145 s⁻¹.

| Maximum across the 108 fine determinations | Observed upper bound | Preset limit |
|---|---:|---:|
| Rim residual divided by w₀ | 3.19 × 10⁻¹⁵ | 10⁻¹⁰ |
| Relative difference of circulation slopes | 5.40 × 10⁻⁹ | 10⁻⁸ |
| Edge rate discrepancy divided by λ, s⁻¹ | 9.13 × 10⁻⁷ | 0.02 |
| Independent area difference, mm² | 7.11 × 10⁻¹⁵ | 10⁻⁹ |
| Independent area rate difference, mm²/s | 2.54 × 10⁻⁸ | 0.00002 |
| Independent radius speed difference, mm/s | 3.22 × 10⁻⁹ | 0.000002 |
| Independent level rate difference, s⁻² | 1.23 × 10⁻⁶ | 0.001 |
| Drift effect on area rate, mm²/s | 2.14 × 10⁻¹² | 10⁻⁸ |
| Drift effect on level rate, s⁻² | 4.00 × 10⁻⁷ | 10⁻⁶ |

The 24 R339 checks at 8 and 9 mm and 24 isolated placement or tilt checks differed by less than 5.37 × 10⁻¹³ mm²/s in net area rate. Across the 24 scaling checks, flow and viscous predictions agreed with recomputation to within 2.35 × 10⁻¹³ and 3.56 × 10⁻¹⁴ mm²/s respectively. These small discrepancies test consistency. The sign decisions retain the much larger preset numerical floors.

## Reproduce from the repository root

Use the [recorded versions](resources.txt), adjusting local interpreter and package paths as needed. Run in fresh disk scratch. Keep partial output on failure and stop. The prerequisite check reads prior hashes and tests only. It does not replay the isolated history.

```bash
set -euo pipefail
dir=$(mktemp -d "$PWD/.preparation.XXXXXXXX.out")
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
ulimit -v 1572864
for r in {339..348}; do
    archive=docs/physics-first/r$r
    sha256sum -c "$archive/inputs.sha256"
    grep -E '^[0-9a-f]{64}  ' "$archive/resources.txt" | sha256sum -c -
done
ev=docs/physics-first/r349
sha256sum -c "$ev/inputs.sha256"
prior=$(sed -n 's/^prior="\(.*\)"$/\1/p' docs/physics-first/r347/REPLAY.md)
prior="$prior tests.test_ring_width tests.test_ring_width_archive tests.test_ring_shape tests.test_ring_shape_archive"
timeout 420 "$wp" -m unittest -v $prior
timeout 420 "$wp" -m unittest -v tests.test_ring_sensitivity
/usr/bin/time -v -o "$dir/measure.time" timeout 420 "$wp" -u -m physics_first.ring_sensitivity_check "$dir/r349"
for name in rates.csv budgets.csv uncertainty.csv controls.json; do
    cmp "$ev/$name" "$dir/r349/$name"
done
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_ring_sensitivity "$dir/r349" "$dir/preparation.png"
cmp "$ev/preparation.png" "$dir/preparation.png"
timeout 420 "$wp" -m unittest -v $prior tests.test_ring_sensitivity tests.test_ring_sensitivity_archive
grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" | sha256sum -c -
```
