# Reproduce the pressure force and circulation check

[Scientific R328](../WATER_FORCE.md) is request R350. Run from the repository root. First reproduce [R327 and its prerequisites](../r327/REPLAY.md) once in order, starting with the R308 and R309 blocks in the same shell. Require successful exits and comparisons and all three verified R325–R327 completion records. Preserve a failure or missing record and inspect the service, processes and logs before any further action. The [driver](../../../physics_first/water_force_check.py) checks the [plan](PLAN.md), bound source and data digests. It does not run earlier replays.

## Commands on daisy

Water Python 3.12.16 with NumPy 2.5.5, SciPy 1.17.1 and CoolProp 7.2.0 ran the checks. The independent R294 comparison uses extended precision with a 64-bit significand. The figure uses system Python 3.14.4 and Matplotlib 3.10.7. Byte comparisons depend on the environment. Use disk scratch because /tmp is nearly full. Set scipy to an empty string if SciPy is already in the water environment.

```bash
set -eu
scratch=$(mktemp -d "$PWD/.r328.XXXXXXXX.out")
export TMPDIR="$scratch"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
scipy="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
unit="water-${scratch##*/}.service"
echo "$unit $scratch"
systemd-run --user --wait --unit="$unit" --working-directory="$PWD" \
  --setenv=PYTHONPATH="$scipy" --setenv=WATER_PYTHON="$wp" \
  /bin/bash physics_first/replay_water.sh r328 "$scratch/run"
grep -Fx 'verified 0' "$scratch/run/result"
```

The [wrapper](../../../physics_first/replay_water.sh) requires a new directory and records the [tests](../../../tests/test_water_force.py), driver and [plotter](../../../physics_first/plot_water_force.py) separately. It compares both data files and the figure before writing the success record. For a lost waiting client, use the [R326 completion procedure](../r326/REPLAY.md#keeping-the-completion-record). For a connected foreground shell without systemd use `PYTHONPATH="$scipy" WATER_PYTHON="$wp" bash physics_first/replay_water.sh r328 "$scratch/run"` and check the same result.

## Reading the result

Join [phases.csv](phases.csv) to [R325](../r325/phases.csv) on n and phase. Row k represents all n centers with (i+2j) mod n = k. A step to the right advances one phase and a step up advances two, including across the periodic cuts. The [calculation](../../../physics_first/water_force.py) uses the supplied means and biases at full precision.

| Field | Location in phase intervals | SI units |
|:---|:---|:---|
| rho_x, rho_y | Positive face at k + ½, k + 1 respectively | kg/m³ |
| force_x, force_y | Same faces, negative pressure gradient | N/m³ |
| accel_x, accel_y | Same faces, force divided by face density | m/s² |
| force_loop | Square of centers with lower left k and center k + 1½ | Pa |
| circulation | Counterclockwise acceleration integral on that square | m²/s² |
| curl | Circulation rate divided by h² | s⁻² |

Prefix `leading_` gives the prediction on the same lattice. Suffix `_gap` means measured minus predicted. In [controls.json](controls.json), stats give phase counts, extrema, indices and RMS. Orders are base-two logarithms of successive RMS ratios above the floors. Unresolved orders are null. Each relative gap divides the RMS of the signed difference by the measured RMS. The combined acceleration uses both face components without interpolating. The force loop is checked against zero directly.

## Independent checks

* Apply the [R294 implementation](../../../physics_first/liquid_imex_2d.py) to a literal periodic square in extended precision, using the unshifted density and the pressure bias. Take the forward x difference of the y accelerations minus the forward y difference of the x accelerations. This tests both seams and the loop area.
* Independently sum four pressure jumps. Subtract the reciprocal density at the lower left corner from every reciprocal face density, using a single fraction for each difference. The common part telescopes exactly. This calculation keeps the small remainder visible without subtracting nearly equal accelerations.
* Integrate both [R320](../r320/isobar.csv) cosine series with the [square factors](../r325/REPLAY.md#integrals-over-one-square). Add the exact mean kinetic energy and 65536 R to the internal energy per volume, remove the kinetic part and compensate the energy datum in the liquid inversion. Compare pressure and the mechanical fields point by point. This changes the quadrature and the datum while retaining the water model. R325 separately checks liquid phase and the absolute pressure inversion against HEOS.
* For the prediction, differentiate the 256-sample cosine series of point density and R325 leading bias coefficient before evaluating them at centers, faces and loop centers. Compare the leading derivative at centers to the independently computed R325 leading rate divided by the signed phase speed. For the analytic wave r = 2 + cos θ and b = cos θ, the loop coefficient C reduces to (r′/r)³. Its derivative is −3 sin² θ (1 + 2 cos θ)/(2 + cos θ)⁴. A test with b = 2 cos 2θ exercises the third derivatives that cancel in the first wave.
* Check constant pressure, constant density, uniform water, the signed four-cell example and P = R². The latter gives exactly −2 times the forward density difference divided by h for acceleration. Check pressure offsets, phase reflection, 72-digit arithmetic, both net forces and the kinetic power. Half of each bounding face's pressure power assigned to a cell must equal minus the divergence of velocity times mean pressure here. This local power identity for uniform velocity leaves the R325 kinetic energy used for inversion unchanged.

## Verification across all grids

The 56-digit and 72-digit face and loop calculations differed by less than 1.11 × 10⁻⁵¹ in SI units. Both net forces, every force loop, the local power identity and the pressure offset check gave zero at working precision. The absolute net kinetic power was below 1.72 × 10⁻⁵⁷ W/m of depth. The alternative four-edge sum differed by less than 2.09 × 10⁻⁵⁷ m²/s². The manufactured checks differed by at most 10⁻⁵⁵. The center derivative agreed with the R325 leading rate within 2.31 × 10⁻¹⁷ Pa/s after multiplying by the signed phase speed.

| Maximum absolute difference, rounded up | Fourier means and shifted inversion | Full R294 square |
|:---|---:|---:|
| Pressure (Pa) | 6.34 × 10⁻¹⁴ | Same input |
| Force (N/m³) | 8.03 × 10⁻¹² | 7.11 × 10⁻¹⁵ |
| Acceleration (m/s²) | 8.05 × 10⁻¹⁵ | 7.81 × 10⁻¹⁸ |
| Circulation rate (m²/s²) | 7.92 × 10⁻²⁴ | 4.58 × 10⁻²¹ |
| Curl (s⁻²) | 9.58 × 10⁻¹⁸ | 1.88 × 10⁻¹⁵ |

The independent integrals agreed to 3.12 × 10⁻¹⁹ kg/m³ and 5.75 × 10⁻¹² J/m³. Inverting at the 227 distinct states counted by grid gave a maximum energy residual below 1.18 × 10⁻³⁵ J/kg. The kinetic subtraction and datum change left at most 9 × 10⁻⁴⁹ J/m³ of arithmetic error. These numerical discrepancies do not measure uncertainty in the physical water model.

All 459 earlier and 21 new tests passed. The four wrapper tests also passed after adding R328. The 68 previous files and three new files matched byte for byte, comparing the R324 water reference after decompression. R325 through R328 each recorded `verified 0`. The [timings](resources.txt) include both measurements and the earlier replay. The new driver took 9.67 s on its first run and 9.01 s on repeat.
