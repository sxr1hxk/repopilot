from pathlib import Path

from repopilot.core import inspect_repository


def make_repo(tmp_path: Path) -> Path:
    (tmp_path / "README.md").write_text(
        "# Demo\n\n## Installation\n\n## Usage\n\n## Contributing\n",
        encoding="utf-8",
    )
    (tmp_path / "LICENSE").write_text("MIT", encoding="utf-8")
    (tmp_path / "CONTRIBUTING.md").write_text("# Contributing", encoding="utf-8")
    (tmp_path / "CODE_OF_CONDUCT.md").write_text("# Code of Conduct", encoding="utf-8")
    return tmp_path


def test_healthy_repository_has_no_errors_or_warnings(tmp_path):
    report = inspect_repository(make_repo(tmp_path))
    assert report.errors == 0
    assert report.warnings == 0


def test_missing_readme_is_an_error(tmp_path):
    report = inspect_repository(tmp_path)
    assert report.errors == 1
    assert "README.md is missing" in report.findings[0].message


def test_missing_recommended_section_is_a_warning(tmp_path):
    make_repo(tmp_path)
    (tmp_path / "README.md").write_text("# Demo\n## Installation\n", encoding="utf-8")
    report = inspect_repository(tmp_path)
    assert any("usage" in item.message for item in report.findings if item.severity == "WARNING")


def test_broken_relative_markdown_link_is_an_error(tmp_path):
    make_repo(tmp_path)
    (tmp_path / "README.md").write_text("# Demo\n[missing](docs/not-here.md)\n", encoding="utf-8")
    report = inspect_repository(tmp_path)
    assert any(item.check == "link" and item.severity == "ERROR" for item in report.findings)


def test_link_outside_repository_is_an_error(tmp_path):
    make_repo(tmp_path)
    (tmp_path / "README.md").write_text("# Demo\n[outside](../../outside.md)\n", encoding="utf-8")
    report = inspect_repository(tmp_path)
    assert any("outside the repository" in item.message for item in report.findings)


def test_json_representation_has_summary(tmp_path):
    report = inspect_repository(make_repo(tmp_path))
    data = report.to_dict()
    assert data["summary"]["errors"] == 0
    assert isinstance(data["findings"], list)


def test_nonexistent_directory_is_reported(tmp_path):
    report = inspect_repository(tmp_path / "missing")
    assert report.errors == 1


def test_angle_bracket_link_with_spaces_and_title_is_resolved(tmp_path):
    make_repo(tmp_path)
    (tmp_path / "guide page.md").write_text("# Guide", encoding="utf-8")
    (tmp_path / "README.md").write_text(
        '# Demo\n[guide](<guide page.md> "Getting started")\n',
        encoding="utf-8",
    )
    report = inspect_repository(tmp_path)
    assert not any(item.check == "link" and item.severity == "ERROR" for item in report.findings)


def test_markdown_examples_in_code_are_not_checked_as_links(tmp_path):
    make_repo(tmp_path)
    (tmp_path / "README.md").write_text(
        "# Demo\nInline example: \x60[fake](missing-inline.md)\x60\n"
        "\x60\x60\x60markdown\n[also fake](missing-fenced.md)\n\x60\x60\x60\n",
        encoding="utf-8",
    )
    report = inspect_repository(tmp_path)
    assert not any(item.check == "link" and item.severity == "ERROR" for item in report.findings)


def test_nested_markdown_links_resolve_from_source_directory(tmp_path):
    make_repo(tmp_path)
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "guide.md").write_text("# Guide", encoding="utf-8")
    (docs / "index.md").write_text("[guide](guide.md)", encoding="utf-8")
    report = inspect_repository(tmp_path)
    assert not any(
        item.check == "link" and item.severity == "ERROR" and item.path == "docs/index.md"
        for item in report.findings
    )
