#!/usr/bin/env bash
# Run alone in a fresh disk export after the R438 and R439 checks. See REPLAY.md.
set -euo pipefail
stage=r440
study=fine_view
archive_entries=54691
input_count=1702
result_count=30
earlier=()

if (( $# != 0 )); then
    echo 'Run this one phase without arguments.' >&2
    exit 2
fi

probe() {
    local label=$1 slope=$2 eta=$3 expected=$4
    measure "$label" "$wp" -BS -m physics_first.ring_fine_view_query "$slope" "$eta"
    grep -q "^J + .* $expected$" "$dir/$label.log"
    grep -q '^J - .* protected$' "$dir/$label.log"
    grep -q '^J = 0 preserves both margins' "$dir/$label.log"
}

run_comparisons() {
    run_tests 50 tests.test_ring_square_flux tests.test_ring_square_flux_archive
    rebuild r440 fine_view 15
    run_tests 54 tests.test_ring_fine_view tests.test_ring_fine_view_archive
    measure independent "$wp" -BS -m tests.check_ring_fine_view "$dir/r440"
    grep -Fxq 'Verified 208 edges, 1072 switches, 1284 arcs, 124 integrals and 880 pairs of means.' \
        "$dir/independent.log"
    probe original 0.001 none unresolved
    probe exact 0.001 0 protected
    probe near 0.001 0.000081489606311 protected
    probe between 0.001 0.00008148960655 'unresolved within cutoff bracket'
    probe past 0.001 0.000081489606823 unresolved
    probe loose 0.001 0.00021 unresolved
    probe known 0.009 none 'wide wave reaches the limit'
    probe zero 0.009 0 unresolved
    probe below 0.009 0.00047051649 unresolved
    probe above 0.009 0.00047051650 'wide wave reaches the limit'
    probe reduced 0.009 0.00048 'wide wave reaches the limit'
    probe full 0.009 0.000496 'wide wave reaches the limit'
    grep -q '^0.500 mm wave at full amplitude excluded' "$dir/reduced.log"
    grep -q '^0.500 mm wave at full amplitude admitted' "$dir/full.log"
    grep -q '^0.250 mm wave at full amplitude admitted' "$dir/zero.log"
    verify
    exit 0
}

set -- comparisons
source docs/physics-first/r387/phases.sh
