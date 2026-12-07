"""Command-line interface for SizeBudget."""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from .checker import check_size_budget


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sizebudget",
        description="Check directory or artifact size budgets and detect accidental bloat.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    p_chk = sub.add_parser("check", help="Check directory or file size budgets")
    p_chk.add_argument("path", default=".", nargs="?", help="Directory or file (default: .)")
    p_chk.add_argument("--max-file-kb", type=float, default=500.0, help="Per-file ceiling in KB (default: 500)")
    p_chk.add_argument("--max-total-mb", type=float, default=10.0, help="Total ceiling in MB (default: 10)")
    p_chk.add_argument("--fail-on-error", action="store_true", help="Exit 1 when any budget/junk violation exists")
    p_chk.add_argument("--json", action="store_true", help="Emit JSON output")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "check":
        try:
            report = check_size_budget(
                args.path,
                max_file_kb=args.max_file_kb,
                max_total_mb=args.max_total_mb,
            )
        except FileNotFoundError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 2

        if args.json:
            print(
                json.dumps(
                    {
                        "files_scanned": report.files_scanned,
                        "total_kb": round(report.total_bytes / 1024.0, 2),
                        "largest_files": [{"path": p, "bytes": b} for p, b in report.largest_files],
                        "findings": [
                            {
                                "rule_id": f.rule_id,
                                "severity": f.severity,
                                "path": f.path,
                                "message": f.message,
                            }
                            for f in report.findings
                        ],
                    },
                    indent=2,
                )
            )
        else:
            print(
                f"Scanned {report.files_scanned} file(s) "
                f"({report.total_bytes / 1024.0:.1f} KB): {len(report.findings)} finding(s)"
            )
            for f in report.findings:
                print(f"[{f.severity}] {f.rule_id} {f.path}: {f.message}")

        if args.fail_on_error and report.findings:
            return 1
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
