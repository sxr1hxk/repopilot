"""Core repository inspection logic."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import unquote, urlparse
from urllib.request import Request, urlopen


@dataclass(frozen=True)
class Finding:
    """A single result emitted by a repository check."""

    severity: str
    check: str
    message: str
    path: str | None = None


@dataclass(frozen=True)
class Report:
    """Results for one inspected repository."""

    root: str
    findings: tuple[Finding, ...]

    @property
    def errors(self) -> int:
        return sum(item.severity == "ERROR" for item in self.findings)

    @property
    def warnings(self) -> int:
        return sum(item.severity == "WARNING" for item in self.findings)

    def to_dict(self) -> dict:
        return {
            "root": self.root,
            "summary": {
                "checks": len(self.findings),
                "errors": self.errors,
                "warnings": self.warnings,
            },
            "findings": [asdict(item) for item in self.findings],
        }


RECOMMENDED_README_SECTIONS = ("installation", "usage", "contributing")
MARKDOWN_LINK_RE = re.compile(r"!?\\[[^\\]]*\\]\\(\\s*(?:<([^>\\n]+)>|([^\\s)]+))")
HEADING_RE = re.compile(r"^#{1,6}\s+(.+?)\s*#*\s*$", re.MULTILINE)


def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return ""


def _markdown_files(root: Path) -> list[Path]:
    ignored = {".git", ".venv", "venv", "node_modules", "__pycache__", ".tox"}
    result = []
    for path in root.rglob("*.md"):
        if any(part in ignored for part in path.relative_to(root).parts):
            continue
        if path.is_file():
            result.append(path)
    return sorted(result)


def _markdown_link_targets(text: str) -> list[str]:
    """Extract inline Markdown destinations while ignoring code examples."""
    # Ignore fenced code blocks, where Markdown syntax is illustrative text.
    text = re.sub(
        r"(?ms)^[ \t]{0,3}(\x60{3,}|~{3,})[^\n]*\n.*?^[ \t]{0,3}\1[ \t]*$",
        "",
        text,
    )
    # Ignore inline code spans.
    text = re.sub(r"\x60+[^\\x60\n]*\x60+", "", text)
    targets = []
    for match in MARKDOWN_LINK_RE.finditer(text):
        raw = match.group(1) or match.group(2) or ""
        target = unquote(raw.strip())
        if target:
            targets.append(target)
    return targets


def inspect_repository(
    root: str | Path,
    *,
    check_links: bool = False,
    timeout: float = 5.0,
) -> Report:
    """Inspect a repository and return findings without modifying any files."""
    base = Path(root).expanduser().resolve()
    findings: list[Finding] = []

    if not base.exists() or not base.is_dir():
        return Report(str(base), (Finding("ERROR", "repository", "Path does not exist or is not a directory."),))

    readme = base / "README.md"
    if not readme.is_file():
        findings.append(Finding("ERROR", "readme", "README.md is missing."))
    else:
        text = _read_text(readme)
        headings = {heading.strip().lower() for heading in HEADING_RE.findall(text)}
        for section in RECOMMENDED_README_SECTIONS:
            if not any(section in heading for heading in headings):
                findings.append(Finding("WARNING", "readme", f"README is missing a recommended section: {section}.", "README.md"))
        findings.append(Finding("INFO", "readme", "README.md found.", "README.md"))

    if not any((base / name).is_file() for name in ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING")):
        findings.append(Finding("WARNING", "license", "No license file found."))
    else:
        findings.append(Finding("INFO", "license", "License file found."))

    if not any((base / name).is_file() for name in ("CONTRIBUTING.md", "CONTRIBUTING")):
        findings.append(Finding("WARNING", "contributing", "No contribution guide found."))
    else:
        findings.append(Finding("INFO", "contributing", "Contribution guide found."))

    if not (base / "CODE_OF_CONDUCT.md").is_file():
        findings.append(Finding("WARNING", "conduct", "No CODE_OF_CONDUCT.md found."))

    markdown_files = _markdown_files(base)
    for markdown_file in markdown_files:
        relative_source = markdown_file.relative_to(base).as_posix()
        source_text = _read_text(markdown_file)
        for target in _markdown_link_targets(source_text):
            if not target or target.startswith("#"):
                continue
            parsed = urlparse(target)
            if parsed.scheme in ("http", "https", "mailto", "data") or target.startswith("//"):
                if check_links and parsed.scheme in ("http", "https"):
                    request = Request(target, method="HEAD", headers={"User-Agent": "RepoPilot/0.1"})
                    try:
                        with urlopen(request, timeout=timeout) as response:
                            if response.status >= 400:
                                findings.append(Finding("ERROR", "link", f"External link returned HTTP {response.status}: {target}", relative_source))
                    except HTTPError as exc:
                        if exc.code == 405:
                            try:
                                with urlopen(Request(target, headers={"User-Agent": "RepoPilot/0.1"}), timeout=timeout) as response:
                                    if response.status >= 400:
                                        findings.append(Finding("ERROR", "link", f"External link returned HTTP {response.status}: {target}", relative_source))
                            except (HTTPError, URLError, TimeoutError) as retry_exc:
                                findings.append(Finding("WARNING", "link", f"Could not verify external link {target}: {retry_exc}", relative_source))
                        else:
                            findings.append(Finding("ERROR", "link", f"External link returned HTTP {exc.code}: {target}", relative_source))
                    except (URLError, TimeoutError, OSError) as exc:
                        findings.append(Finding("WARNING", "link", f"Could not verify external link {target}: {exc}", relative_source))
                continue
            if parsed.scheme:
                continue
            local_path = (markdown_file.parent / parsed.path).resolve()
            try:
                local_path.relative_to(base)
            except ValueError:
                findings.append(Finding("ERROR", "link", f"Link points outside the repository: {target}", relative_source))
                continue
            if parsed.path and not local_path.exists():
                findings.append(Finding("ERROR", "link", f"Broken relative link: {target}", relative_source))

    findings.append(Finding("INFO", "markdown", f"Scanned {len(markdown_files)} Markdown file(s)."))
    return Report(str(base), tuple(findings))
