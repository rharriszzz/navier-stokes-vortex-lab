#!/usr/bin/env bash
# Run each of maps, traces, comparisons, response, rounding, recording, starts, intervals, lag_sign and exact_lag. See REPLAY.md.
set -euo pipefail
stage=r425
study=exact_lag
earlier=(retrace agreement secant flight parity tangent remainder signal order ambiguity
         consistent coexist allowance separation contact reuse movements registration frontier rounding components clearance display arrows vertical anchors hidden alignment origin baseline unequal mismatch lag coupling signs gaps intervals lag_sign)
archive_entries=33257
input_count=1157
result_count=31
before=2056
added=46

# Keep each command separately timed under the original limit.
part=${1:-}
if [[ $part == response || $part == rounding || $part == recording || $part == starts || $part == intervals || $part == lag_sign || $part == exact_lag ]]; then
    set -- comparisons
fi

run_comparisons() {
    case "$part" in
        comparisons)
            rebuild r387 retrace 9
            rebuild r388 agreement 5
            rebuild r389 secant 11
            rebuild r390 flight 7
            rebuild r391 parity 9
            rebuild r392 tangent 16
            rebuild r393 remainder 17
            ;;
        response)
            rebuild r394 signal 15
            rebuild r395 order 7
            rebuild r396 ambiguity 6
            rebuild r397 consistent 6
            rebuild r398 coexist 10
            rebuild r399 allowance 7
            rebuild r400 separation 7
            rebuild r401 contact 6
            rebuild r402 reuse 9
            rebuild r403 movements 10
            rebuild r404 registration 10
            rebuild r405 frontier 8
            measure audit "$wp" -m physics_first.ring_frontier_lp "$dir/r405"
            ;;
        rounding)
            rebuild r406 rounding 8
            rebuild r407 components 7
            rebuild r408 clearance 7
            rebuild r409 display 8
            rebuild r410 arrows 7
            ;;
        recording)
            rebuild r411 vertical 8
            rebuild r412 anchors 10
            rebuild r413 hidden 8
            rebuild r414 alignment 8
            rebuild r415 origin 7
            ;;
        starts)
            rebuild r416 baseline 7
            rebuild r417 unequal 8
            rebuild r418 mismatch 7
            rebuild r419 lag 9
            rebuild r420 coupling 8
            ;;
        intervals)
            rebuild r421 signs 8
            rebuild r422 gaps 10
            rebuild r423 intervals 10
            ;;
        lag_sign)
            rebuild r424 lag_sign 11
            ;;
        exact_lag)
            rebuild r425 exact_lag 12
            # Keep the same tests in order. Release the older suites' cached
            # archives before loading the magnitude sweep and its certificates.
            run_tests "$before" "${prior[@]}"
            run_tests "$added" "tests.test_ring_$study" "tests.test_ring_${study}_archive"
            ;;
    esac
    verify
    exit 0
}

source docs/physics-first/r387/phases.sh
