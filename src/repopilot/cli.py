"""Command-line interface for RepoPilot."""

from __future__ import annotations

import argparse
import json
import sys

from repopilot import __version__
from repopilot.core import inspect_repository


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="repopilot",
        description="Check repository essentials and Markdown links.",
    )
    parser.add_argument("path", nargs="?", default=".", help="Repository path (default: current directory)")
    parser.add_argument("--check-links", action="store_true", help="Also check external HTTP(S) links")
    parser.add_argument("--timeout", type=float, default=5.0, help="Timeout in seconds for external link checks")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.timeout <= 0:
        print("error: --timeout must be greater than zero", file=sys.stderr)
        return 2

    report = inspect_repository(args.path, check_links=args.check_links, timeout=args.timeout)
    if args.json:
        print(json.dumps(report.to_dict(), indent=2))
    else:
        print(f"RepoPilot report: {report.root}")
        print(f"Checks: {len(report.findings)}  Errors: {report.errors}  Warnings: {report.warnings}")
        for finding in report.findings:
            location = f" [{finding.path}]" if finding.path else ""
            print(f"{finding.severity:<7} {finding.message}{location}")
    return 1 if report.errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
