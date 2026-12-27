#!/usr/bin/env bash
set -euo pipefail
exec python3 "packages/universal-domain-harness/src/harness_cli.py" "$@" --profile "open-5w1h-timeline-engine"
