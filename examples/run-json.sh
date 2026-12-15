#!/usr/bin/env bash
set -euo pipefail
echo 'Running SizeBudget checks'
pytest -q
