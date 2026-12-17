# Reproduce the circular-vortex comparison

[Scientific R303](../CIRCULAR_TRANSFER.md) uses the [R302 flux](../../../physics_first/flux_work.py), the [R297 Cartesian operators](../../../physics_first/disk_circulation.py), the [sampling and prediction code](../../../physics_first/circular_transfer.py) and the [driver](../../../physics_first/circular_transfer_check.py). It reads R297 fields, the R300 disturbance specification and earlier test evidence. No water restart is needed.

On PC/WSL2 daisy the water environment used Python 3.12.16, NumPy 2.5.5, SciPy 1.17.1 and CoolProp 7.2.0. Omit the cache line if SciPy is installed. The plot used system Python 3.14.4 and Matplotlib 3.10.7. Run from the repository root. Binary comparisons depend on the environment.

```bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
scratch=$(mktemp -d "$PWD/vortex-r303.XXXXXXXX")
export TMPDIR="$scratch" MPLCONFIGDIR="$scratch/mpl"
ev=docs/physics-first/r303
"$wp" -m unittest -v tests.test_circular_transfer tests.test_two_interval \
  tests.test_flux_work tests.test_split_work tests.test_tilted_shear \
  tests.test_disk_kinetic tests.test_disk_circulation tests.test_disk_spokes \
  tests.test_disk_staggered tests.test_disk_mass_balance tests.test_rotating_disk \
  tests.test_liquid_imex_2d tests.test_water_shear tests.test_liquid_imex \
  tests.test_water_acoustics
"$wp" -m physics_first.disk_circulation_check "$scratch/r297"
cmp docs/physics-first/r297/controls.json "$scratch/r297/controls.json"
cmp docs/physics-first/r297/core.npz "$scratch/r297/core.npz"
"$wp" -m physics_first.flux_work_check "$scratch/r301.json"
cmp docs/physics-first/r301/controls.json "$scratch/r301.json"
"$wp" -m physics_first.flux_work_check --two-interval "$scratch/r302.json"
cmp docs/physics-first/r302/controls.json "$scratch/r302.json"
/usr/bin/time -v -o "$scratch/resources.txt" "$wp" -m physics_first.circular_transfer_check "$scratch/verify"
for f in controls.json core.npz; do cmp "$ev/$f" "$scratch/verify/$f"; done
env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_circular_transfer \
  "$scratch/verify" "$scratch/verify/signs.png"
cmp "$ev/signs.png" "$scratch/verify/signs.png"
```

All 93 targeted tests passed. The R297 measurements and fields, R301 and R302 measurements, and R303 [measurements](controls.json), [fields](core.npz) and [figure](signs.png) reproduced byte for byte. The [timed R303 run](resources.txt) took 11.51 s and peaked at 206,708 KiB RSS with zero reported swaps. Timings are outside the byte comparisons.

## Reading the evidence

- The driver repeats the [R301](../r301/REPLAY.md) and [R302](../r302/REPLAY.md) prerequisites, shears and disturbed work checks with the original limits, including the [R297 controls](../r297/REPLAY.md). Its JSON gives the gate summaries. The full reports are replayed separately above. Stop on a failed prerequisite or total radial RMS at or above 0.001 m/s². Either gives exit 1. Invalid input integration or archive agreement raises an exception. Exit 0 records a complete static comparison.
- The four cases use prefixes `midpoint_one`, `midpoint_two`, `face_one`, `face_two`. One means zero weight and two means −1/6. All compare to the R297 zero-weight midpoint result for corrected and new signs. In JSON, `worst` maximizes absolute total rate error, `worst_wrong` restricts that search to wrong signs, and `old_worst` tracks R296 cell 27695. Symmetry can yield ties to rounding precision.
- In the NPZ, `cell_id`, `center_m` and `cell_reference_s` match R297 exactly. Each case has `rate_pressure`, `rate_advection`, `rate_stress` and `rate_total` in s⁻¹. Each uses the counterclockwise loop of the corresponding acceleration divided by the measured initial velocity loop. Total uses the sum of accelerations directly. `leading_advection_s` predicts advection. `leading_bias` predicts the relative difference of `circulation_m2_s` from the common `true_circulation_m2_s`. The integrated diffusion reference is independent of both measured loops.
- The radial summaries and zero-based worst edge indices refer to the [original edge arrays](../r297/core.npz), in their exact stored order. The driver matches both coordinates and axes for every case. It checks the baseline radial and native arrays against R297 within 10⁻¹² m/s², advection and total rates within 10⁻¹⁰ s⁻¹, and every baseline sign exactly. Floating-point operations differ between the rotational and momentum forms.
- For refinement, shrink the 225² lattice about its center by three. An original cell index i maps to 3(i − 112) + 113 on each axis. Only the 3,560 matched cells enter this curl check. The 30 mm radial test stays on the original grid. Unused wraparound edges are NaN so reaching the seam would contaminate a measured value. Recover coarse curl as `rate_advection * circulation_m2_s / h**2` and compare to `fine_advective_curl_s2`. For fractional rates multiply the latter by (h/3)² and divide by `fine_circulation_m2_s`.
- Six-point Gauss integration of face-normal velocity is checked by endpoint differences of Ψ = Γ∞ [log z + E₁(z)]/(4π), z = r²/a², with u = −∂y Ψ and v = ∂x Ψ. The dual corners avoid z = 0. Require absolute agreement better than 10⁻¹³ m/s. Independent tangential quadrature around each square must match the area integral of Gaussian vorticity from error functions to 10⁻¹² relative. [Seven new tests](../../../tests/test_circular_transfer.py) include the reduced circular prediction using a power series, sign transitions, initial bias, refinement, density correction, stencil limits and forced stops. The [plotter](../../../physics_first/plot_circular_transfer.py) uses only the archived cell arrays.
