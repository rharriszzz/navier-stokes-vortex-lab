#!/usr/bin/env bash
# Run separately with maps, traces and comparisons. See REPLAY.md.
set -euo pipefail
stage=r387
study=retrace
earlier=()
archive_entries=4780
input_count=328
result_count=22
before=878
after=911

run_comparisons() {
    rebuild r387 retrace 9
}

source docs/physics-first/r387/phases.sh
