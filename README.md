# SizeBudget

Zero-dependency repository and build-artifact bloat guard for CI/CD pipelines.

## Features

- **Per-file size ceiling (`SB001`)** — Flags any file exceeding `--max-file-kb`.
- **Total directory budget (`SB002`)** — Flags when total payload size exceeds `--max-total-mb`.
- **Junk & accidental artifact detection (`SB003`)** — Flags `.DS_Store`, `Thumbs.db`, `*.log`, `*.tmp`, and unignored large binary blobs.
- **CI-ready** — Emits `--json` reports and `--fail-on-error` exit gates.

## Installation

```bash
pip install -e .
```

## Usage

```bash
sizebudget check dist/ --max-file-kb 500 --max-total-mb 10 --fail-on-error --json
```
