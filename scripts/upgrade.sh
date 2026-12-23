#!/usr/bin/env bash
# Upgrade the managed library files and preserve unowned content.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
exec python3 -B scripts/install.py upgrade "$@"
