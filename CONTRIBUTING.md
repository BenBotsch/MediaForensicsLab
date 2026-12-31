# Contributing

`develop` is the working branch and `main` contains releases. Commits follow [Conventional Commits](https://www.conventionalcommits.org/).

1. Choose a feature with the status `ready` in the [backlog](docs/planning/backlog.md).
2. Set its status to `in_progress` in the feature file and in the backlog in the same commit.
3. Work according to [AGENTS.md](AGENTS.md) and the [definition of done](docs/planning/definition-of-done.md).
4. Run the checks.

```sh
uv sync --frozen
uv run --frozen ruff check .
uv run --frozen ruff format --check .
uv run --frozen mypy
uv run --frozen pytest
uv run --frozen python scripts/validate_planning.py
uv run --frozen python scripts/build_fixtures.py --check
```

The checks need [uv](https://docs.astral.sh/uv/), which installs the locked tools. They need no GPU and no private key. CI runs them on Ubuntu and Windows, audits the locked packages and tests the wheel in a fresh environment.
