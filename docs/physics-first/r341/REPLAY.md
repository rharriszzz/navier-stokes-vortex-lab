# Flow and viscosity on the saved isolated ring

[Result](../RING_BALANCE.md) · [Plan set before measurement](PLAN.md) · [Inputs](inputs.sha256) · [Integrals](../../../physics_first/ring_balance.py) · [Driver](../../../physics_first/ring_balance_check.py) · [Plot](../../../physics_first/plot_ring_balance.py) · [Controls](../../../tests/test_ring_balance.py) · [Archive tests](../../../tests/test_ring_balance_archive.py) · [Timings and hashes](resources.txt)

## Why the level speed drops out

Use the [axisymmetric no-swirl equations](../RING_EVOLUTION.md#equations-and-finite-boundary) on the meridional plane. Let w = ωθ, v = (uᵣ,u𝓏), and ∇ and div here denote ordinary **two-dimensional** derivatives in (r,z). Use dA = dr dz without a cylindrical volume weight. Write σ = uᵣ/r for the local fractional stretching rate of an azimuthal material segment. The three-dimensional divergence condition gives div v = −σ. The viscous term q includes the change of the azimuthal unit vector around the axis.

```text
q = ν (wᵣᵣ + wᵣ/r + w𝓏𝓏 − w/r²) = ν div (wᵣ + w/r, w𝓏)
∂ₜw = −v · ∇w + σw + q = −div(w v) + q
```

Take D to be the peak component of w ≥ λ, S its area and V the outward normal speed of its boundary. Require λ > 0 and ∫ᴅ w dA = f Γ₀, with f = ¼, ½ or ¾ and Γ₀ = 0.0036 m²/s. The [changing-level identity](../r339/REPLAY.md#moving-the-boundary) follows by differentiating the integral. Because w = λ on the moving rim, its boundary term is λ ∮ V ds = λ Ṡ, regardless of how λ changes.

```text
0 = ∫ᴅ ∂ₜw dA + λ Ṡ
Ṡ = U + Dν
U  = −∫ᴅ σ dA          = ∮ (uᵣ dz − u𝓏 dr)
Dν = −∫ᴅ q dA / λ      = −(ν/λ) ∮ [(wᵣ + w/r) dz − w𝓏 dr]
```

The path is counterclockwise in the (r,z) plot, so the outward line element is (dz,−dr). For the velocity circulation the same path has **negative** azimuthal orientation and requires −∮(uᵣ dr + u𝓏 dz). Stretching already enters U through the planar divergence. Adding a second stretching contribution would count it twice. An axial translation makes no contribution. The saved σ, q and λ are in s⁻¹, s⁻² and s⁻¹. Both terms above are in m²/s before multiplication by 10⁶ for mm²/s.

In the rim check the extra cylindrical contribution is −ν ∮ dz/r = +ν ∫ᴅ dA/r². It ranged from +0.01605 to +0.08158 mm²/s. A scalar planar heat operator would omit it. Also, since w decreases outward, the other diffusion term equals (ν/λ) ∮ |∇w| ds. Even at fixed ν the edge gradient, perimeter and level can all change.

## Measurements and controls

The [archived fields](../ring-evolution/n16_L80_s4_fields.npz) contain two velocity components, w, σ and q at 41 outputs, 0.5 ms apart. Keep the [R340 sampling and component checks](../r340/REPLAY.md), including the 0.25 mm patch, polynomial bounds, positive descent, unique level and no extrapolation. Use the saved [levels and areas](../r340/series.csv), [measurement sensitivities](../r340/uncertainty.csv) and ν = 1.003395 × 10⁻⁶ m²/s. Read float32 samples and use float64 arithmetic. Construct independent quintic splines of the five channels. On each saved level, cut the rim by bisection and integrate w, σ and q on 128 polar rays with 24 Gauss points each. On a second set of 256 half-offset rays, differentiate the closed path by Fourier modes. Check the area, spline primitive for flux and velocity circulation, then use just velocity and the w spline and its derivatives to check both rates.

The [rate table](rates.csv) gives the primary rates as flow and viscous, their independent checks as rim_flow and rim_viscous, and the signed part of rim_viscous due to w/r as cylindrical. Flux, green_flux and loop are in m²/s. Level is in s⁻¹, area in mm², time in seconds. All 123 levels came directly from R340. Reconstructed areas differed by at most 2.23 × 10⁻¹⁶ in relative terms. The smallest scaled descent and conditioning measures exceeded 0.457 and 0.248. The velocity circulation agreed with the enclosed flux within 1.73 × 10⁻⁶ Γ₀. The maximum absolute disagreements between the two flow and two viscous calculations were respectively 0.000105 and 0.0000692 mm²/s. Adding (0.25, −0.125) m/s to the rim velocities changed the integrated flow by less than 1.09 × 10⁻¹³ mm²/s. This tests a closed integral. A uniform radial shift is not an axisymmetric incompressible flow.

For a known flow check, set uᵣ = b r and u𝓏 = 0.18 − 2 b z on a circular cut of a planar Gaussian. U must equal −b S for positive, negative and zero b. This manufactured strain only tests geometry and transport. The test also checks the closed-form cylindrical integral 2πν(R/√(R²−ρ²) − 1) for a circle of radius ρ centered at r = R.

For the heat check take the [analytic Bessel ring](../../../physics_first/axis_ring.py) with squared width s = a² + 4νt, a = 2 mm and R = 15 mm. Let k = 2rR/s and d² = (r−R)²+z². Differentiate the scaled Bessel expression for w at fixed (r,z).

```text
q = 4ν ∂ₛw = (4νw/s) [d²/s − ½ − k (I₀(k)/I₁(k) − 1)]
```

Test q independently with a finite-difference vector Laplacian. For the direct area derivative, solve the fixed-flux problem on 192 rays with 32 radial nodes at s ± h and s ± 2h, for h = 0.002a² and 0.001a². Multiply the fourth-order derivative by 4ν. The two estimates at 0, 10 and 20 ms agreed with the integral of −q/λ within 5.0 × 10⁻⁹ mm²/s. Sampling w and q to float32 with zero or half-cell offsets in either coordinate gave 36 checks. The largest interior and rim errors were below 3.44 × 10⁻⁷ and 1.65 × 10⁻⁶ mm²/s. This family has no flow contribution.

| Share | Adjusted release rate | Sampled flow magnitude below | Sampled viscosity | Rim viscosity |
|---|---:|---:|---:|---:|
| 25% | 3.643864 | 2 × 10⁻¹⁴ | 3.643837 | 3.643864 |
| 50% | 8.779770 | 3 × 10⁻¹⁴ | 8.779735 | 8.779770 |
| 75% | 17.560123 | 3 × 10⁻¹¹ | 17.560134 | 17.560122 |

*Rates in mm²/s.* Use the [isolated R339 terms](../r339/budgets.csv) with only diffusion scaled by 1.003395/1.0034. The flow vanishes analytically by reflection at release. Retain the full [R339 rate uncertainty](../r339/comparison.csv) for this tangent.

## How to read the error columns

Each rate has 12 nonnegative components in [rates.csv](rates.csv). Their sum is the corresponding error. Use the [fixed plan](PLAN.md). Independently change the spline degree, origin, radial and angular orders, root tolerance, float32 rounding direction and subsampling phase. Each alternative solves the level again at the same circulation. For the flux sensitivity alone shift the target in both directions by |polar − target| + |Green − polar| + |loop − polar|. For changes in both directions or several phases take the largest absolute effect. The remaining terms are the floor, absolute release bias, absolute rim discrepancy and control (drift for U, worst sampled heat error for Dν). No cancellation or assumed convergence order.

[balance.csv](balance.csv) contains one history for each share. Names containing rate or slope use mm²/s. The suffix mm2 denotes an integral in mm² or a contribution to its uncertainty. The remaining change columns use percent of the sampled release area and their errors and differences use percentage points. The flow and viscous columns here are **accumulated** contributions. Their sum is total. The observed change comes from R340. Constant is the adjusted initial rate times elapsed time on the same area scale. Delta means minus the initial rate for rates, or minus constant for changes. Residual means observed minus total. Slope residual means differenced slope minus summed rate.

For each rate integrate from release with Simpson weights on pairs of 0.5 ms intervals, using 3/8 on a trailing triple for odd counts and a trapezoid for a single interval. Integrate rate errors with absolute weights. Add absolute changes to composite trapezoids and to 1 ms Simpson sampling with a final 0.5 ms trapezoid as needed. For example, at half circulation over 20 ms the integrals and sensitivities are

| Contribution | Signed integral, mm² | Measurement, mm² | Trapezoids, mm² | Double spacing, mm² |
|---|---:|---:|---:|---:|
| Flow | −0.06471975 | 8.62 × 10⁻⁶ | 4.58 × 10⁻⁶ | 3.68 × 10⁻⁹ |
| Viscosity | +0.17821493 | 9.84 × 10⁻⁶ | 6.09 × 10⁻⁷ | 6.59 × 10⁻¹⁰ |

For sampled release area S₀ use e = 10⁻⁶ + |S₀,analytic/S₀ − 1|. For an integral I with absolute error E, the change is 100 I/S₀ with uncertainty 100(E + e|I|)/[S₀(1−e)]. Apply the same scaling to the constant prediction. Sum uncertainties for both sums and differences. This retains common errors even where they might cancel.

Independently differentiate the R340 areas with a five-point polynomial stencil. Center it where possible and shift it at the ends. Compare with three points and five points at twice the interval. Add both absolute changes, a floor of 0.0001 mm²/s, e times the absolute slope and the absolute derivative weights applied to the R340 area errors scaled by S₀(1+e)/100. The last one-sided stencil has weights (3, −16, 36, −48, 25)/(12 Δt), which explains the large endpoint sensitivity.

Across all 123 rows the largest absolute slope discrepancy was below 0.00442 mm²/s and the largest accumulated residual below 0.000343 points. Neither residual exceeded its combined measurement sensitivity. For the half-area the maximum accumulated discrepancy was below 0.0000131 points. Uncertainty in the observed area change dominates its final residual. These checks share the sampled flow and contour. Discretization of the underlying simulation may contribute to discrepancies and is unquantified for this observable.

Apply the [R291 criterion](../r291/PROTOCOL.md) separately to each signed quantity at the final three times. All must have the same sign and each must exceed four times its own uncertainty. See last_three under each fraction in [controls.json](controls.json). These empirical sensitivities have no statistical coverage interpretation.

## Reproduce from the repository root

Run the [R340 replay block](../r340/REPLAY.md#reproduce-from-the-repository-root) once first, including both sets of hashes, the 41 tests, four data files and the plot. Retain its shell, fresh disk scratch directory, suite, interpreter and limits. Stop on failure and keep partial evidence. The commands below load saved fields only.

```bash
ev=docs/physics-first/r341
sha256sum -c "$ev/inputs.sha256"
grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" | sha256sum -c -
timeout 420 "$wp" -m unittest -v $suite tests.test_ring_snapshots tests.test_ring_snapshots_archive tests.test_ring_balance tests.test_ring_balance_archive
/usr/bin/time -v -o "$dir/balance.time" timeout 420 "$wp" -u -m physics_first.ring_balance_check "$dir/r341"
for name in rates.csv balance.csv controls.json; do cmp "$ev/$name" "$dir/r341/$name"; done
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_ring_balance "$dir/r341" "$dir/balance.png"
cmp "$ev/balance.png" "$dir/balance.png"
```

The archive tests independently reconstruct the quadratures, finite differences, error sums and decisions. Exact replay bytes can depend on library versions.
