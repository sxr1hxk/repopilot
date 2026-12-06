import json

from repopilot.cli import main


def test_cli_prints_json_and_returns_success(tmp_path, capsys):
    (tmp_path / "README.md").write_text(
        "# Demo\n## Installation\n## Usage\n## Contributing\n",
        encoding="utf-8",
    )
    (tmp_path / "LICENSE").write_text("MIT", encoding="utf-8")
    (tmp_path / "CONTRIBUTING.md").write_text("# Contributing", encoding="utf-8")
    (tmp_path / "CODE_OF_CONDUCT.md").write_text("# Conduct", encoding="utf-8")

    exit_code = main([str(tmp_path), "--json"])

    output = json.loads(capsys.readouterr().out)
    assert exit_code == 0
    assert output["summary"]["errors"] == 0


def test_cli_returns_one_when_repository_has_errors(tmp_path, capsys):
    exit_code = main([str(tmp_path)])

    assert exit_code == 1
    assert "README.md is missing" in capsys.readouterr().out


def test_cli_rejects_non_positive_timeout(tmp_path, capsys):
    exit_code = main([str(tmp_path), "--timeout", "0"])

    captured = capsys.readouterr()
    assert exit_code == 2
    assert "--timeout must be greater than zero" in captured.err
