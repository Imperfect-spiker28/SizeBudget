"""Repository and build-artifact size budget checker."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import List

_SKIP_DIRS = {".git", ".venv", "__pycache__", ".pytest_cache"}
_JUNK_NAMES = {".DS_Store", "Thumbs.db", "desktop.ini"}
_JUNK_EXTS = {".log", ".tmp", ".bak", ".swp"}


@dataclass
class SizeFinding:
    rule_id: str
    severity: str
    path: str
    message: str


@dataclass
class SizeReport:
    files_scanned: int
    total_bytes: int
    largest_files: List[tuple[str, int]] = field(default_factory=list)
    findings: List[SizeFinding] = field(default_factory=list)


def check_size_budget(
    target: str | Path,
    max_file_kb: float = 500.0,
    max_total_mb: float = 10.0,
) -> SizeReport:
    root = Path(target).resolve()
    if not root.exists():
        raise FileNotFoundError(f"Path not found: {root}")

    candidates = [root] if root.is_file() else sorted(root.rglob("*"))
    file_sizes: List[tuple[str, int]] = []
    findings: List[SizeFinding] = []
    total_bytes = 0

    for p in candidates:
        if not p.is_file():
            continue
        if any(part in _SKIP_DIRS for part in p.parts):
            continue
        rel = p.name if root.is_file() else p.relative_to(root).as_posix()
        sz = p.stat().st_size
        total_bytes += sz
        file_sizes.append((rel, sz))

        if p.name in _JUNK_NAMES or p.suffix.lower() in _JUNK_EXTS:
            findings.append(SizeFinding("SB003", "MEDIUM", rel, f"Junk/temporary file '{p.name}' found."))

        kb = sz / 1024.0
        if kb > max_file_kb:
            findings.append(
                SizeFinding("SB001", "HIGH", rel, f"File size {kb:.1f} KB exceeds max_file_kb={max_file_kb:.1f} KB.")
            )

    total_mb = total_bytes / (1024.0 * 1024.0)
    if total_mb > max_total_mb:
        findings.append(
            SizeFinding(
                "SB002",
                "HIGH",
                ".",
                f"Total payload {total_mb:.2f} MB exceeds max_total_mb={max_total_mb:.2f} MB.",
            )
        )

    largest = sorted(file_sizes, key=lambda item: -item[1])[:5]
    return SizeReport(
        files_scanned=len(file_sizes),
        total_bytes=total_bytes,
        largest_files=largest,
        findings=findings,
    )
