#!/usr/bin/env bash
# Stream the structured primary immediately, then show final cleanup and preserve failure.
set -euo pipefail
umask 077

receipt="${1:?receipt path}"
shift
[[ "$#" -gt 0 ]]
# The probe's stdout is exclusively safe, bounded, structured receipts.
# Both records reach the immutable job log before the CI gate returns red.
"$@" | tee "$receipt"
