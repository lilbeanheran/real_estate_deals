#!/usr/bin/env bash
# Small helper to run the scanner from the project root.
set -euo pipefail
cd "$(dirname "$0")/.."
source ./real_estate/bin/activate || true
python -m src.scanner
