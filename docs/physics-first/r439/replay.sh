#!/usr/bin/env bash
# Run in a fresh disk export after verifying the R438 prerequisite. See REPLAY.md.
set -euo pipefail
stage=r439
study=square_flux
archive_entries=52990
input_count=1672
result_count=29
earlier=()

if (( $# != 0 )); then
    echo 'Run this one phase without arguments.' >&2
    exit 2
fi

run_comparisons() {
    # Repeat the map, direct observation, transfer and signed velocity tests.
    run_tests 175 tests.test_ring_{map,mean_direct,gap_width,gap_point,fixed_transfer,signed_transfer,velocity}{,_archive}
    rebuild r439 square_flux 15
    run_tests 50 tests.test_ring_square_flux tests.test_ring_square_flux_archive
    measure independent "$wp" -BS -m tests.check_ring_square_flux "$dir/r439"
    grep -Fxq 'Verified 104 crossings, 108 arcs and 12 full integrals against all 220 centers.' \
        "$dir/independent.log"
    local value
    for value in 0 0.00075 0.001 0.009 0.29; do
        measure "slope_$value" "$wp" -BS -m physics_first.ring_square_flux_query "$value"
    done
    grep -q '^J + .* protected$' "$dir/slope_0.00075.log"
    grep -q '^J + .* unresolved$' "$dir/slope_0.001.log"
    grep -q '^J + .* wave reaches the limit$' "$dir/slope_0.009.log"
    grep -q '^J - .* protected$' "$dir/slope_0.009.log"
    grep -q '^J - .* wave reaches the limit$' "$dir/slope_0.29.log"
    verify
    exit 0
}

set -- comparisons
source docs/physics-first/r387/phases.sh
