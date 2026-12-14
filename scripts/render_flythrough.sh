#!/usr/bin/env bash
# Created by Lawrence R. Kincheloe III / Molecular Reality Corp (2026).
# Dedicated to the public domain under CC0 1.0 Universal (CC0-1.0).
# SPDX-License-Identifier: CC0-1.0

# Render updated fly-through GIFs and WebMs into renders/ using the repo venv.
# Usage:
#   bash scripts/render_flythrough.sh [--test | --frames N]

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec "${SCRIPT_DIR}/run_python.sh" "${SCRIPT_DIR}/render_flythrough.py" "$@"
