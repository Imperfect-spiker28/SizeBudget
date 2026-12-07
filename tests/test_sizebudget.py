"""Tests for SizeBudget."""

from __future__ import annotations

import json
from pathlib import Path

from sizebudget.cli import main


def test_clean_directory_passes_budget(tmp_path: Path, capsys) -> None:
    (tmp_path / "app.py").write_text("print('ok')\n", encoding="utf-8")
    assert main(["check", str(tmp_path), "--max-file-kb", "10", "--fail-on-error", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["findings"] == []


def test_detects_oversized_file_and_junk(tmp_path: Path, capsys) -> None:
    (tmp_path / ".DS_Store").write_bytes(b"junk")
    (tmp_path / "big.bin").write_bytes(b"x" * 4096)

    rc = main(["check", str(tmp_path), "--max-file-kb", "1.0", "--fail-on-error", "--json"])
    assert rc == 1
    payload = json.loads(capsys.readouterr().out)
    ids = {f["rule_id"] for f in payload["findings"]}
    assert {"SB001", "SB003"}.issubset(ids)
