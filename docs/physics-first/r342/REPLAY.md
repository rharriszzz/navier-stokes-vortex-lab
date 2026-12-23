# Following a material loop on saved velocity fields

[Result and figure](../RING_MATERIAL.md) · [Plan set before tracking](PLAN.md) · [Inputs](inputs.sha256) · [Trajectory and integrals](../../../physics_first/ring_material.py) · [Driver](../../../physics_first/ring_material_check.py) · [Plotter](../../../physics_first/plot_ring_material.py) · [Controls](../../../tests/test_ring_material.py) · [Archive tests](../../../tests/test_ring_material_archive.py) · [Resources and hashes](resources.txt)

## Which area and circulation move with the water?

Use the [no-swirl equations](../RING_EVOLUTION.md#equations-and-finite-boundary) with v = (uᵣ, u𝓏), signed w = ωθ and σ = uᵣ/r. The axes in this section are (r,z). Write div for ordinary planar divergence and dA = dr dz. The [previous derivation](../r341/REPLAY.md#why-the-level-speed-drops-out) gives

```text
div v = −σ                       div(r v) = 0
∂ₜw = −div(w v) + q              q = ν div(wᵣ + w/r, w𝓏)
```

Initialize D with the connected contour enclosing f Γ₀, using Γ₀ = 0.0036 m²/s, f = ¼, ½ or ¾, ν = 1.003395 × 10⁻⁶ m²/s. Now let every boundary point move at v. For any field g, differentiating its integral over D adds ∮g v·n ds to the integral of ∂ₜg. For g = 1, r and w this gives the following identities. The rim runs counterclockwise in the plotted plane, with outward line element (dz,−dr).

```text
A = ∫ᴅ dA                     dA/dt = ∮ (uᵣ dz − u𝓏 dr) = −∫ᴅ σ dA
M = ∫ᴅ r dA                   dM/dt = 0
C = ∫ᴅ w dA                   dC/dt = ν ∮ [(wᵣ + w/r) dz − w𝓏 dr] = ∫ᴅ q dA
C = −∮ (uᵣ dr + u𝓏 dz)        mean vorticity = C/A
```

The velocity integral needs a minus sign because the positive azimuthal normal points opposite the plotted plane's positive normal. Material volume is 2πM. Its constancy implies that A times the mean radius M/A stays fixed. The advective flux cancels point by point with boundary motion in the circulation balance. The remaining viscous term uses **local** w/r. In the primary loop at 20 ms the gradient term was −0.001233322 and the cylindrical term +0.000002624 m²/s². The sum was −0.001230698 m²/s². A constant-level substitution would even give the wrong sign for that cylindrical contribution, since ∮ dz/r = −∫ᴅ dA/r².

The fixed-circulation contour selects a new level at each time. Its flow term samples that contour. The flow contribution in [R341](../r341/balance.csv) cannot be used as the area change of a material loop. The left panel of the [figure](material.png) overlays the saved material loop on the final [R340 level](../r340/series.csv) drawn from a quintic interpolant of w on a 601² display grid. No measurement uses that display grid.

## Path, identity and quadrature checks

Verify the [five archived channels and frame times](../r340/REPLAY.md#what-the-archive-stores), [six marker positions](../ring-evolution/n16_L80_s4.csv) and the earlier hashes. For the three primary curves at release, use R340's certified peak, 40 radial bisections and its exact saved levels. Label 256 points by increasing angle without a duplicate endpoint. Include the six original markers, starting at their saved release coordinates. There is no later fit to any marked position or vorticity level.

Use classical RK4 in 125 µs steps with a cubic spline through the 41 velocity frames, evaluated at each stage time before fitting tensor quintic splines in space. Use binary64 on the binary32 archive. Reject a point outside the open patch at any stage. The path check uses the original run's jointly integrated markers, which used its native fields, local cubic interpolation and third-order time stepping. Across 246 positions the maximum displacement difference was 1.010 × 10⁻⁸ m. Translation and uniform strain uᵣ = b r, u𝓏 = 0.13 − 2 b z at b = −4, 0, +4 s⁻¹ verify the paths independently. The nonzero cases have r(t) = r₀ exp(bt) and z(t) − 0.13/(2b) = (z₀ − 0.13/(2b)) exp(−2bt).

At every substep endpoint use the independently carried marker that started at the ridge as a common origin. Require positive small angular increments that sum to 2π, short chords and separation of adjacent polygons. Each polygon intersects each ray once. Test radii at the union of both sets of vertex directions. Between consecutive directions two straight edges cannot cross and then uncross. On the primary path the largest angle was below 0.030 rad, the longest chord below 0.068 mm and the smallest gap above 0.477 mm. This checks the three material polygons against each other. The fixed-circulation contours can cross their material counterparts.

For each saved loop write p(θ) for a point with release label θ, c for the carried origin and d = p − c. Use the fan c + s d for 0 ≤ s ≤ 1. The area element is s det(d, ∂θp) ds dθ. Differentiate in θ with Fourier modes. Require a positive determinant at every node and a small norm in the upper quarter of Fourier modes. Use 24 Gauss nodes in s. Compare with ∮(r−cᵣ) dz and ½∮(r²−cᵣ²) dz for A and M. The archive tests also use sixth-order centered differences in label index, independent of the spectral derivative.

| Check on all three loops and 41 outputs | Largest absolute discrepancy below |
|---|---:|
| Area and M versus Green integrals, relative | 6 × 10⁻¹⁶ |
| Drift in M, relative | 6.54 × 10⁻⁸ |
| Velocity versus vorticity circulation | 5.78 × 10⁻⁹ m²/s |
| Outward flow versus integrated negative stretch | 7.03 × 10⁻¹¹ m²/s |
| Rim versus interior viscous transport | 9.95 × 10⁻⁹ m²/s² |
| Area change versus integrated flow | 4.69 × 10⁻⁷ percentage points |
| Circulation change versus integrated viscosity | 0.000435 percentage points |

An elliptical manufactured case uses uᵣ = b r and u𝓏 = −2 b z − a r⁴/4. Here w = a r³, q = 8ν a r and the cylindrical term supplies 2ν a M, one quarter of the viscous rate. Reversed and crossing polygons, unresolved modes, extrapolation, faulty rates, volume drift and a wrong circulation sign are tested as refusals. These checks share archived data where indicated. There is no new simulation or solver accuracy estimate.

## Reading the archive and uncertainties

- [paths.npz](paths.npz) stores time_s, fractions, loops_m with dimensions (41, 3, 256, 2), markers_m and signed marker_errors_m with dimensions (41, 6, 2). The last index is (r,z). Errors are tracked minus saved marker coordinates.
- [integrals.csv](integrals.csv) stores SI values. Area, volume and circulation denote A, M and C. Flow and viscous are the two signed rim rates. Disk terms integrate −σ and q. Gradient and cylinder sum to viscous. Marker is the largest distance to the six references. The Jacobian includes the angular weight. [controls.json](controls.json) gives extrema for every trajectory variant and the final three-output decisions. Reference data include the earlier R339 release values and the R341 seed checks.
- [uncertainty.csv](uncertainty.csv) lists nonnegative components and sums in the corresponding SI units. Use the [plan](PLAN.md) floors. Add absolute disagreement with each independent check. Approximate sensitivity to a normal displacement by the loop perimeter times the maximum marker distance that frame times the largest absolute rim integrand (1, r, w, σ or q). A marker error is a proxy for displacement elsewhere. For A and C include the release discrepancy against the analytic area and f Γ₀ in the initial errors.
- Reprocess the whole path for each separate change. Cubic changes spatial interpolation and linear changes temporal interpolation. Cadence uses alternate velocity frames for tracking while measuring all 41 saved fields. Subsampling takes the largest of four spatial phases. Steps halves the RK4 count. Labels retains alternate points. Radial halves the Gauss order. Precision shifts all sampled channels by one binary32 spacing up or down. Seed varies only the initial target using the [release residuals](../r341/rates.csv). For the last two take the larger absolute effect. All paths after seeding carry the original labels.
- [series.csv](series.csv) records percent changes with uncertainties in percentage points. For a ratio X/B propagate absolute errors e and b as (e + |X/B| b)/(B−b). Use the respective measured release denominators. Apply this again to the circulation ratio divided by the area ratio for mean vorticity. The fixed change and error come directly from R340. Area gap means material minus fixed. Every difference sums both errors.
- For flow and viscous the integral, measurement, trapezoid and interval columns are in m² and m²/s respectively. Apply [Simpson and trailing-panel rules](../r341/REPLAY.md#how-to-read-the-error-columns) to each rim rate. Add absolute weights on measurement errors, the change to trapezoids and the change to double spacing. Normalize each integral by its measured initial scale including that scale's error. Residual means observed change minus normalized integral.

Apply the strict [R291 rule](../r291/PROTOCOL.md) separately at 19, 19.5 and 20 ms. Require a common sign and uncertainty less than one quarter of the absolute value at each time. All three volume drifts and both kinds of closure residual have unresolved signs. The sensitivities have no statistical coverage interpretation.

## Reproduce from the repository root

First run the [R341 verification and replay](../r341/REPLAY.md#reproduce-from-the-repository-root), including its R340 prerequisite, in new disk scratch. Retain that shell, limits, interpreter, one-thread settings, PYTHONPATH, dir and suite. Use equivalent local paths elsewhere. This run used the recorded numerical Python 3.12.16 and system Python 3.14.4 for plotting with SciPy 1.16.3. Plot and archive bytes may depend on library versions. Stop on failure and retain partial evidence.

```bash
set -euo pipefail
ev=docs/physics-first/r342
sha256sum -c "$ev/inputs.sha256"
grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" | sha256sum -c -
prior="$suite tests.test_ring_snapshots tests.test_ring_snapshots_archive tests.test_ring_balance tests.test_ring_balance_archive"
timeout 420 "$wp" -m unittest -v $prior tests.test_ring_material tests.test_ring_material_archive
/usr/bin/time -v -o "$dir/material.time" timeout 420 "$wp" -u -m physics_first.ring_material_check "$dir/tracking"
for name in integrals.csv paths.npz uncertainty.csv series.csv controls.json; do
    cmp "$ev/$name" "$dir/tracking/$name"
done
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_ring_material "$dir/tracking" "$dir/material.png"
cmp "$ev/material.png" "$dir/material.png"
```

The [first caller error](load_failure.txt) occurred after numerical imports during archive loading. The caller unpacked five values from the six-field reader. The process exited before seeding or tracking and left its output directory empty. Corrected the unpacking, added the release-input test and used fresh output for the complete measurement. No one-use solver allocation applies to this offline analysis. No scientific limit changed.
