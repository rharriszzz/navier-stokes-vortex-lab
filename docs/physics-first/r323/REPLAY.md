# Reproduce the mass moments and torque test

[Scientific R323](../ISOBAR_MOMENTS.md) is request R343. Follow the [R322 replay](../r322/REPLAY.md) first, starting with R308 and R309 in the same shell and continuing through R322 in order. Stop at any failed prerequisite, independent control, unresolved contradiction or resource limit. The [driver](../../../physics_first/isobar_moments_check.py) verifies the [plan](PLAN.md), data and prior source digests without starting the earlier runs.

Run from the repository root. PC/WSL2 daisy used water Python 3.12.16 with NumPy 2.5.5, SciPy 1.17.1, CoolProp 7.2.0 and 64 significand bits in long double. Omit PYTHONPATH if SciPy is installed there. System Python 3.14.4 with Matplotlib 3.10.7 generated the figure. Byte matches depend on the environment. Use fresh ignored disk scratch because /tmp is nearly full.

```bash
set -eu
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
scratch=$(mktemp -d "$PWD/.r323.XXXXXXXX.out")
export TMPDIR="$scratch" MPLCONFIGDIR="$scratch/mpl"
ev=docs/physics-first/r323
(
  ulimit -v 1572864
  /usr/bin/time -v -o "$scratch/tests.txt" timeout 180 "$wp" -m unittest -v tests.test_isobar_moments
  /usr/bin/time -v -o "$scratch/driver.txt" timeout 180 "$wp" -m physics_first.isobar_moments_check "$scratch/controls.json"
  cmp "$ev/controls.json" "$scratch/controls.json"
  /usr/bin/time -v -o "$scratch/plot.txt" env -u PYTHONPATH MPLBACKEND=Agg timeout 180 python3 \
    -m physics_first.plot_isobar_moments "$scratch/controls.json" "$scratch/moments.png"
  cmp "$ev/moments.png" "$scratch/moments.png"
)
```

## Reading the data

In [controls.json](controls.json) the three exact examples use rational strings. The water calculation also uses fractions, rounded to binary64 for display after the checks. Water phases 128, 64 and 0 are A, B and C. The three shifts are mass flux per unit speed minus arithmetic mean density. The two sums count all unequal faces along x and y for the horizontal pattern. The [figure](moments.png) shows the central crop, mass shifts in g/m³ and changes relative to centered cross transfers. Its [plotter](../../../physics_first/plot_isobar_moments.py) compares the changes with the two independent face counts.

Each curve has centered and coupled records for eight cases. The [plan](PLAN.md) gives the exact inputs. Vectors are ordered x, y. For water, excess_mass is in kg/m. The momentum, first_rate and error vectors are in kg/s. Subtract momentum from first_rate to get error. Divide first_rate by excess_mass to obtain the motion of the excess mass center when that mass is nonzero. The cross entries give the integrated y momentum crossing x cuts and x momentum crossing y cuts, each after exterior subtraction. Their difference is torque per unit depth in N. Positive is counterclockwise. The pressure_peak is the maximum absolute local pressure rate in Pa/s.

The [finite audit](../../../physics_first/isobar_moments.py) compares all component rates to receipts from interior transfers only. The exterior mass, dual mass, advective momentum, kinetic, internal and total energy fluxes in direction j are respectively

```text
ρ₀ wⱼ,  ρ₀ wⱼ,  ρ₀ wᵢ wⱼ,  ρ₀ k wⱼ,  ρ₀ s₀ wⱼ,  [ρ₀(s₀ + k) + p] wⱼ
k = (u² + v²)/2.
```

Uniform pressure adds no momentum difference. Each cell kinetic flux is independently recovered from the three mass fluxes in each component direction with weights (1,2,1) times wᵢ²/8. This also detects a closed circulation of incorrect kinetic transfers, invisible in local rates. The centered control reuses [R320](../../../physics_first/water_translation.py). The coupled calculation calls [R322](../../../physics_first/isobar_pair.py) unchanged.

## Water sensitivity

The [R321 checks](../../../physics_first/isobar_budget_check.py) repeat the three liquid states from the printed table and compare to fresh HEOS pressure-temperature flashes, pressure derivatives and the independent isobaric slope. Write q = s − ρ pᵣ/pₑ and G = ρs. A separate calculation uses the slope column at each endpoint and the secant slope d = ΔG/Δρ. It gives δ = Δρ [(q_R−d)/Δq − 1/2]. The largest displacement discrepancy was 1.93 × 10⁻¹⁶ kg/m³ or less.

Use a = 10⁻⁸ kg/m³, b = 10⁻⁶ J/kg and e = 10⁻⁸ (|q_L|+|q_R|)/2 as in [R322](../r322/REPLAY.md#reading-the-pair-checks). Perturb each of the three states independently, using the same perturbed state wherever it occurs. The change in N = q̄ Δρ − ΔG is bounded by

```text
B = e |Δρ| + 2a (|q̄| + e) + Σ over L,R [a |s| + b (ρ+a)].
```

Since δ = N/Δq and the denominator can change by at most 2e, an absolute error bound is (B + 2e |δ|)/(|Δq| − 2e). Require a positive denominator. The three shift_bounds use this formula. For the x and y errors use the multiplicities in the [face table](../ISOBAR_MOMENTS.md#count-the-seven-faces) and scale by h² times the absolute speed component. For torque the signed counts are −1,+1,−1, so sum the three bounds once each and multiply by h² |uv|. The sensitivity flags compare each absolute signal with its bound before rounding. These are numerical bounds for the specified inputs. They do not estimate experimental uncertainty.

## Verification

All 353 earlier tests and 20 [new tests](../../../tests/test_isobar_moments.py) passed. All 54 prerequisite comparisons, the new JSON and the figure matched byte for byte. The tests include a separate 65-digit torque from the slope column, the exact cubic rates, a datum shift, changes of origin, shifts across both seams and corruptions of boundary, local and global balances. A separate 70-digit scalar audit used the slope column, tangent intercepts and the four immediate neighbors of each point to reproduce the excess mass, both first rates, torque and pressure peak on all 16 water cases. Absolute discrepancies stayed below 10⁻¹⁸ kg/m, 10⁻¹⁹ kg/s, 10⁻²⁰ N and 10⁻⁶ Pa/s respectively.

[Timings](resources.txt) include the combined prerequisites, initial tests and outputs, the added kinetic cut check and test, figure label adjustment, replay and scalar audit. The final tests, driver and plot took 1.37, 3.16 and 0.32 s with peak RSS at most 139612 KiB. No repair search, production changes, new time integration or full historical suite.
