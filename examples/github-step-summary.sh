#!/usr/bin/env bash
echo '### SizeBudget Verification' >> "$GITHUB_STEP_SUMMARY"
pytest -q >> "$GITHUB_STEP_SUMMARY"
