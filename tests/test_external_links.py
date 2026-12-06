from urllib.error import HTTPError, URLError

from repopilot import core


class FakeResponse:
    status = 200

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def _repository_with_link(tmp_path, target):
    (tmp_path / "README.md").write_text(
        "# Demo\n[external](" + target + ")\n",
        encoding="utf-8",
    )
    return tmp_path


def test_external_http_error_is_reported(monkeypatch, tmp_path):
    def fake_urlopen(request, timeout):
        raise HTTPError(request.full_url, 404, "Not Found", None, None)

    monkeypatch.setattr(core, "urlopen", fake_urlopen)
    report = core.inspect_repository(
        _repository_with_link(tmp_path, "https://example.invalid/missing"),
        check_links=True,
    )

    assert any("HTTP 404" in item.message and item.severity == "ERROR" for item in report.findings)


def test_head_not_allowed_falls_back_to_get(monkeypatch, tmp_path):
    methods = []

    def fake_urlopen(request, timeout):
        methods.append(request.get_method())
        if request.get_method() == "HEAD":
            raise HTTPError(request.full_url, 405, "Method Not Allowed", None, None)
        return FakeResponse()

    monkeypatch.setattr(core, "urlopen", fake_urlopen)
    report = core.inspect_repository(
        _repository_with_link(tmp_path, "https://example.invalid/page"),
        check_links=True,
    )

    assert methods == ["HEAD", "GET"]
    assert not any(item.check == "link" and item.severity == "ERROR" for item in report.findings)


def test_external_network_failure_is_a_warning(monkeypatch, tmp_path):
    def fake_urlopen(request, timeout):
        raise URLError("temporary DNS failure")

    monkeypatch.setattr(core, "urlopen", fake_urlopen)
    report = core.inspect_repository(
        _repository_with_link(tmp_path, "https://example.invalid/page"),
        check_links=True,
    )

    assert any(item.check == "link" and item.severity == "WARNING" for item in report.findings)
