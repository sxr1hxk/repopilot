from pathlib import Path

import pytest

from repopilot.audit import audit_repository, report_json


def make_healthy_repo(root: Path) -> Path:
    (root / "README.md").write_text("# Demo\n\n" + ("A useful project. " * 8), encoding="utf-8")
    (root / "LICENSE").write_text("MIT", encoding="utf-8")
    (root / "CONTRIBUTING.md").write_text("Contribute here.", encoding="utf-8")
    (root / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
    (root / ".github" / "workflows").mkdir(parents=True)
    return root


def test_healthy_repository_has_no_findings(tmp_path: Path) -> None:
    assert audit_repository(make_healthy_repo(tmp_path)) == []


def test_missing_maintenance_files_are_reported(tmp_path: Path) -> None:
    findings = audit_repository(tmp_path)
    codes = {finding.code for finding in findings}
    assert {"README_MISSING", "LICENSE_MISSING", "CONTRIBUTING_MISSING", "CI_MISSING"} <= codes


def test_readme_without_title_is_reported(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("This is a sufficiently long README. " * 5)
    assert "README_NO_TITLE" in {item.code for item in audit_repository(tmp_path)}


def test_short_readme_is_reported(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("# Hi")
    assert "README_TOO_SHORT" in {item.code for item in audit_repository(tmp_path)}


def test_nonexistent_path_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        audit_repository(tmp_path / "missing")


def test_json_report_is_valid_and_stable(tmp_path: Path) -> None:
    findings = audit_repository(tmp_path)
    output = report_json(findings)
    assert '"code": "CI_MISSING"' in output
    assert output.endswith("]")
