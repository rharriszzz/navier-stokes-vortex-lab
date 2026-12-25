#!/usr/bin/env bash
# Run at the repository root. Each replay uses its own disk directory.
set -euo pipefail
dir=$(mktemp -d "$PWD/.r376.XXXXXXXX.out")
echo "Replay in $dir"
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1
export PYTHONPATH="${WATER_SCIPY_PATH:-$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB}"
wp="${WATER_PYTHON:-$HOME/.local/opt/water-acoustics/tools/bin/python}"
plot="${WATER_PLOT_PYTHON:-/usr/bin/python3}"
ulimit -v 1572864
for r in {339..375}; do
    archive=docs/physics-first/r$r
    cat "$archive/inputs.sha256"
    grep -E '^[0-9a-f]{64}  ' "$archive/resources.txt"
done > "$dir/prior.sha256"
test "$(wc -l < "$dir/prior.sha256")" -eq 2309
ev=docs/physics-first/r376
test "$(wc -l < docs/physics-first/r374/partial.sha256)" -eq 29
test "$(wc -l < "$ev/inputs.sha256")" -eq 115
sha256sum --check --quiet "$dir/prior.sha256" docs/physics-first/r374/partial.sha256 "$ev/inputs.sha256"
prior="tests.test_ring_contour tests.test_ring_contour_archive tests.test_ring_radius"
prior="$prior tests.test_ring_radius_archive tests.test_ring_strain tests.test_ring_sections"
prior="$prior tests.test_ring_concentration tests.test_ring_snapshots tests.test_ring_snapshots_archive"
prior="$prior tests.test_ring_balance tests.test_ring_balance_archive tests.test_ring_material"
prior="$prior tests.test_ring_material_archive tests.test_ring_overlap tests.test_ring_overlap_archive"
prior="$prior tests.test_ring_exchange tests.test_ring_exchange_archive tests.test_ring_spin"
prior="$prior tests.test_ring_spin_archive tests.test_ring_partition tests.test_ring_partition_archive"
prior="$prior tests.test_ring_width tests.test_ring_width_archive tests.test_ring_shape"
prior="$prior tests.test_ring_shape_archive tests.test_ring_sensitivity tests.test_ring_sensitivity_archive"
prior="$prior tests.test_ring_onset tests.test_ring_onset_archive tests.test_ring_sides"
prior="$prior tests.test_ring_sides_archive tests.test_ring_far tests.test_ring_calibration"
prior="$prior tests.test_ring_calibration_archive tests.test_ring_map tests.test_ring_map_archive"
prior="$prior tests.test_ring_grid tests.test_ring_grid_archive tests.test_ring_cubic"
prior="$prior tests.test_ring_cubic_archive tests.test_ring_phase tests.test_ring_phase_archive"
prior="$prior tests.test_ring_mixed tests.test_ring_mixed_archive tests.test_ring_offsets"
prior="$prior tests.test_ring_offsets_archive tests.test_ring_transfer tests.test_ring_transfer_archive"
prior="$prior tests.test_ring_average tests.test_ring_average_archive tests.test_ring_windows"
prior="$prior tests.test_ring_windows_archive tests.test_ring_reconstruct tests.test_ring_reconstruct_archive"
prior="$prior tests.test_ring_mean_bound tests.test_ring_mean_bound_archive tests.test_ring_mean_range"
prior="$prior tests.test_ring_mean_range_archive tests.test_ring_mean_direct tests.test_ring_mean_direct_archive"
prior="$prior tests.test_ring_mean_transfer tests.test_ring_mean_transfer_archive"
prior="$prior tests.test_ring_assumed_width tests.test_ring_assumed_width_archive"
prior="$prior tests.test_ring_width_sites tests.test_ring_width_sites_archive"
prior="$prior tests.test_ring_width_bound tests.test_ring_width_bound_archive"
prior="$prior tests.test_ring_width_range tests.test_ring_width_range_archive"
prior="$prior tests.test_ring_phase_chord tests.test_ring_phase_chord_archive"
prior="$prior tests.test_ring_joint_shifts tests.test_ring_joint_shifts_archive"
prior="$prior tests.test_ring_true_width tests.test_ring_true_width_archive"
prior="$prior tests.test_ring_slope_axes tests.test_ring_slope_axes_archive"
prior="$prior tests.test_ring_gap_width tests.test_ring_gap_width_archive"

run_tests() {
    local count=$1
    shift
    /usr/bin/time -f '%e %M %x' -o "$dir/$count.time" timeout 420 "$wp" -m unittest "$@" 2>&1 | tee "$dir/$count.log"
    grep -q "^Ran $count tests in " "$dir/$count.log"
    grep -qx 'OK' "$dir/$count.log"
    cat "$dir/$count.time"
}

run_tests 499 $prior
/usr/bin/time -f '%e %M %x' -o "$dir/measure.time" timeout 420 "$wp" -u -m physics_first.ring_gap_point_check "$dir/r376"
cat "$dir/measure.time"
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg "$plot" -m physics_first.plot_ring_gap_point "$dir/r376" "$dir/r376/gap_point.png"
files=("$ev"/*.csv "$ev/controls.json" "$ev/gap_point.png")
test "${#files[@]}" -eq 33
test "$(find "$dir/r376" -type f | wc -l)" -eq 33
for path in "${files[@]}"; do
    cmp "$path" "$dir/r376/${path##*/}"
done
echo "All 33 generated files matched."
run_tests 526 $prior tests.test_ring_gap_point tests.test_ring_gap_point_archive
grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" > "$dir/result.sha256"
test "$(wc -l < "$dir/result.sha256")" -eq 47
sha256sum --check --quiet "$dir/result.sha256"
echo "Verified 47 result hashes."
