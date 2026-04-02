# git-hooks

Holds pre-commit hooks that I want to use across multiple repos.

## Hooks

### `check-pre-commit-pins`

Ensures `.pre-commit-config.yaml`/`.yml` files pin hook repos to commit hashes rather than tags. Tags can be silently moved to point to a different (potentially malicious) commit.

### `check-github-actions-pins`

Ensures GitHub Actions workflow and action files under `.github/` pin all `uses:` references to commit hashes. Local actions (`./path`) and `docker://` references are ignored.

## Usage

Add to your `.pre-commit-config.yaml`:

```yaml
repos:
  - repo: https://github.com/mcbottcher/git-hooks
    rev: <commit-sha>
    hooks:
      - id: check-pre-commit-pins
      - id: check-github-actions-pins
```

Then install the hooks:

```sh
pre-commit install
```

To run the hooks manually against all files:

```sh
pre-commit run --all-files check-pre-commit-pins
pre-commit run --all-files check-github-actions-pins
```

## Development

This project uses [uv](https://docs.astral.sh/uv/) for dependency management.

### Setup

```sh
uv sync --group dev
```

### Running tests

```sh
uv run pytest
```

To run a specific test file:

```sh
uv run pytest tests/test_check_pre_commit_pins.py
uv run pytest tests/test_check_github_actions_pins.py
```
