"""Deterministic, offline repository health checks."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable
import json


@dataclass(frozen=True)
class Finding:
    """A single repository audit result."""

    code: str
    severity: str
    message: str
    path: str | None = None

    def to_dict(self) -> dict[str, str | None]:
        return asdict(self)


REQUIRED_FILES = {
    "README.md": ("README_MISSING", "A README helps users understand the project."),
    "LICENSE": ("LICENSE_MISSING", "A license clarifies how others may use the project."),
    "CONTRIBUTING.md": (
        "CONTRIBUTING_MISSING",
        "Contribution instructions make it easier to participate.",
    ),
}
CI_PATHS = (".github/workflows", ".gitlab-ci.yml", ".circleci/config.yml")


def _has_ci(root: Path) -> bool:
    return any((root / candidate).exists() for candidate in CI_PATHS)


def audit_repository(root: str | Path) -> list[Finding]:
    """Inspect common repository-maintenance essentials without network access."""
    path = Path(root).expanduser().resolve()
    if not path.exists():
        raise FileNotFoundError(f"Repository path does not exist: {path}")
    if not path.is_dir():
        raise NotADirectoryError(f"Repository path is not a directory: {path}")

    findings: list[Finding] = []
    for filename, (code, message) in REQUIRED_FILES.items():
        if not (path / filename).is_file():
            findings.append(Finding(code, "warning", message, filename))

    readme = path / "README.md"
    if readme.is_file():
        content = readme.read_text(encoding="utf-8", errors="replace").strip()
        if len(content) < 80:
            findings.append(
                Finding(
                    "README_TOO_SHORT",
                    "info",
                    "README is very short; consider adding purpose, setup, and usage.",
                    "README.md",
                )
            )
        if not content.startswith("# "):
            findings.append(
                Finding(
                    "README_NO_TITLE",
                    "warning",
                    "Start README.md with a level-one Markdown heading.",
                    "README.md",
                )
            )

    if not _has_ci(path):
        findings.append(
            Finding(
                "CI_MISSING",
                "warning",
                "No common continuous-integration configuration was found.",
            )
        )

    if not (path / ".gitignore").is_file():
        findings.append(
            Finding(
                "GITIGNORE_MISSING",
                "info",
                "A .gitignore helps prevent accidental commits of generated files.",
                ".gitignore",
            )
        )

    return sorted(findings, key=lambda item: (item.severity, item.code))


def report_json(findings: Iterable[Finding]) -> str:
    """Serialize findings as stable, pretty-printed JSON."""
    return json.dumps([item.to_dict() for item in findings], indent=2, sort_keys=True)
