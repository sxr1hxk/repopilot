# Contributing to RepoPilot

Thanks for considering a contribution. Small, focused improvements are welcome.

## Before you start

- Search existing issues and pull requests to avoid duplicate work.
- For substantial changes, open an issue first to discuss the proposed approach.
- Keep changes focused and explain the problem they solve.

## Development setup

RepoPilot supports Python 3.10 and newer.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
pytest
```

On Windows PowerShell, activate the environment with
`..venv\Scripts\Activate.ps1`.

## Pull requests

1. Create a branch from `main`.
2. Add or update tests for behavior changes.
3. Run the test suite locally.
4. Update documentation when user-facing behavior changes.
5. Open a pull request with a clear description and relevant context.

Please do not include unrelated formatting changes. Be respectful in reviews and
assume good intent.

## Reporting bugs

Include your Python version, operating system, the command you ran, the observed
output, and the output you expected. Remove secrets and private repository data
from logs before sharing them.
