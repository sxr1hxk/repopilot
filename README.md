# RepoPilot

[![CI](https://github.com/sxr1hxk/repopilot/actions/workflows/ci.yml/badge.svg)](https://github.com/sxr1hxk/repopilot/actions/workflows/ci.yml)


RepoPilot is a small, dependency-free command-line tool that checks the basic
health of a software repository. It helps maintainers catch missing project
essentials and broken local documentation links before they become contributor
friction.

## Features

- Check for common repository files such as a license and contribution guide.
- Check README structure for useful sections.
- Find broken relative links in Markdown files.
- Optionally check HTTP(S) links with a configurable timeout.
- Print a readable summary or machine-readable JSON.
- Run locally or in continuous integration.

## Requirements

- Python 3.10 or newer
- No runtime dependencies

## Installation

From a clone of this repository:

```bash
python -m pip install .
```

For development:

```bash
python -m pip install -e ".[dev]"
```

## Quickstart

Run the checks against the current directory:

```bash
repopilot .
```

Check external links as well (this makes network requests and can report transient network failures as warnings):

```bash
repopilot . --check-links
```

Emit JSON for scripts and CI integrations:

```bash
repopilot . --json
```

RepoPilot exits with status code `1` when it finds errors and `0` when no
errors are reported. Warnings are informational and do not fail the command.

## What is checked?

| Check | Result |
| --- | --- |
| README exists | Error if missing |
| README sections | Warning for missing recommended sections |
| License file | Warning if missing |
| Contribution guide | Warning if missing |
| Code of conduct | Informational warning if missing |
| Markdown relative links | Error when a target does not exist |
| External HTTP(S) links | Checked only with `--check-links` |

The recommended README sections are **installation**, **usage**, and
**contributing**. Section matching is case-insensitive.

RepoPilot checks inline Markdown links. It does not yet implement the full
CommonMark specification, reference-style links, or heading-fragment validation.
External link checks use HTTP requests and may be affected by rate limits,
firewalls, redirects, or temporary network failures.

## Example output

```text
RepoPilot report: /path/to/project
Checks: 7  Errors: 0  Warnings: 2

WARNING  README is missing a recommended section: contributing
WARNING  No CODE_OF_CONDUCT.md found
```

## GitHub Actions

A basic workflow is included at `.github/workflows/ci.yml`. You can also add
RepoPilot to another repository's workflow after publishing a release or
installing it from a package index.

## Development

```bash
python -m pip install -e ".[dev]"
pytest
```

Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.
Security-related reports should follow [SECURITY.md](SECURITY.md).

## Project status

RepoPilot is an early-stage community project. Checks are intentionally
conservative: a warning is a suggestion, not a claim that a repository is
poorly maintained. False positives and platform-specific edge cases should be
reported with a reproducible example.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
