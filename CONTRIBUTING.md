# Contributing

Issues and pull requests are welcome. This file is the setup and the exact
commands; the [README](README.md) says what numericaltop does.

## Setup

| Path | What it is |
|---|---|
| `src/numericaltop/` | the solver package; `__main__.py` is the command line |
| `tests/test_core.py` | unit tests and the published 60 x 20 benchmark |
| `pyproject.toml` | package metadata; pytest finds `src/` through it |
| `requirements.txt` | numpy and scipy, for CI |

You need Python 3.10 or newer: `pip install -r requirements.txt pytest`.

numericaltop is clean-room code (see the README). Please only contribute code you
wrote yourself from the method, not code copied or translated from other
topology-optimisation programs.

## Before you open a pull request

These are what CI runs (`.github/workflows/`):

```sh
pip install -r requirements.txt pytest
python -m pytest -q
```

## Conventions

- **GitHub Actions are pinned to a full commit SHA** with the version in a
  comment; Dependabot proposes updates.

## Issues and pull requests

Open an issue first for anything beyond a typo, saying what you want and why.
Work on a branch named `<issue number>-short-name`, and start the pull request
description with `Closes #<number>`. Wait for CI to be green; the maintainer
merges with a rebase (linear history).
