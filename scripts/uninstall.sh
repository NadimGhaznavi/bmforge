#!/usr/bin/env bash
# Remove the managed BMForge library payload.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
exec python3 -B scripts/install.py uninstall "$@"
