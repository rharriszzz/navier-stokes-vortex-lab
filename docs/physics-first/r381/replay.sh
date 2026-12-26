#!/usr/bin/env bash
# Run at the repository root. Each replay uses its own disk directory.
set -euo pipefail
dir=$(mktemp -d "$PWD/.r381.XXXXXXXX.out")
echo "Replay in $dir"
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export VECLIB_MAXIMUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1
export PYTHONPATH="${WATER_SCIPY_PATH:-$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB}"
wp="${WATER_PYTHON:-$HOME/.local/opt/water-acoustics/tools/bin/python}"
plot="${WATER_PLOT_PYTHON:-/usr/bin/python3}"
ulimit -v 1572864
for r in {339..380}; do
    archive=docs/physics-first/r$r
    cat "$archive/inputs.sha256"
    grep -E '^[0-9a-f]{64}  ' "$archive/resources.txt"
done > "$dir/prior.sha256"
test "$(wc -l < "$dir/prior.sha256")" -eq 3224
ev=docs/physics-first/r381
test "$(wc -l < docs/physics-first/r374/partial.sha256)" -eq 29
test "$(wc -l < "$ev/inputs.sha256")" -eq 161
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
prior="$prior tests.test_ring_gap_point tests.test_ring_gap_point_archive"
prior="$prior tests.test_ring_fixed_transfer tests.test_ring_fixed_transfer_archive"
prior="$prior tests.test_ring_signed_transfer tests.test_ring_signed_transfer_archive"
prior="$prior tests.test_ring_velocity tests.test_ring_velocity_archive"
prior="$prior tests.test_ring_gain tests.test_ring_gain_archive"

measure() {
    local label=$1
    shift
    /usr/bin/time -f '%e %M %x' -o "$dir/$label.time" timeout 420 "$@" 2>&1 | tee "$dir/$label.log"
    printf '%s ' "$label"
    cat "$dir/$label.time"
}

run_tests() {
    local count=$1
    shift
    measure "$count" "$wp" -m unittest "$@"
    grep -q "^Ran $count tests in " "$dir/$count.log"
    grep -qx 'OK' "$dir/$count.log"
}

compare_generated() {
    local study=$1
    local count=$2
    shift 2
    test "$#" -eq "$count"
    test "$(find "$dir/$study" -type f | wc -l)" -eq "$count"
    local path
    for path in "$@"; do
        cmp "$path" "$dir/$study/${path##*/}"
    done
    echo "$study matched all $count generated files."
}

grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" > "$dir/result.sha256"
test "$(wc -l < "$dir/result.sha256")" -eq 28
sha256sum --check --quiet "$dir/result.sha256"
run_tests 657 $prior

# This driver also recovers all 13 direct R375 and R376 tables.
old=docs/physics-first/r379
measure readings "$wp" -u -m physics_first.ring_velocity_check "$dir/r379"
measure weights_plot env -u PYTHONPATH MPLBACKEND=Agg "$plot" -m physics_first.plot_ring_velocity \
    "$dir/r379" "$dir/r379/velocity.png"
compare_generated r379 16 "$old"/*.csv "$old/controls.json" "$old/velocity.png"

measure gains "$wp" -u -m physics_first.ring_gain_check "$dir/r380"
measure gains_plot env -u PYTHONPATH MPLBACKEND=Agg "$plot" -m physics_first.plot_ring_gain \
    "$dir/r380" "$dir/r380/gain.png"
gains=docs/physics-first/r380
compare_generated r380 10 "$gains"/*.csv "$gains/gain.png"

measure direction "$wp" -u -m physics_first.ring_direction_check "$dir/r381"
measure direction_plot env -u PYTHONPATH MPLBACKEND=Agg "$plot" -m physics_first.plot_ring_direction \
    "$dir/r381" "$dir/r381/direction.png"
compare_generated r381 16 "$ev"/*.csv "$ev/direction.png"
run_tests 696 $prior tests.test_ring_direction tests.test_ring_direction_archive
sha256sum --check --quiet "$dir/prior.sha256" docs/physics-first/r374/partial.sha256 \
    "$ev/inputs.sha256" "$dir/result.sha256"
echo "Verified 3,224 prior entries, 29 interruption hashes, 161 inputs and 28 result hashes."
