# Developing mthds-plugins

The build script, the checks and the unit tests are a small Python project, `mthds-plugins-tools`, which `make install` installs into `.venv` with uv. The build itself is described in [Build targets](build-targets.md).

## The Python interpreter

The development interpreter is the one `.python-version` names at the repository root. The Makefile hands that version to every uv command it runs, and uv reads the same file when it runs outside the Makefile, so the next `make` rebuilds an environment that was made on another Python onto the pinned one. To try another version, run `PYTHON_VERSION=<version> make install`, for example `PYTHON_VERSION=3.14 make install`, and the next plain `make install` returns the environment to the pin. The CI workflows read the same file, so a pull request is checked and tested on the version you develop on.

## Tests

The unit tests live in `tests/` and run in CI on every pull request, draft or ready, once: the `Unit tests` job of `tests.yml` runs `make gha-tests`, which reports every failing test rather than stopping at the first, while the `Validate skills` job of `checks.yml` runs `make check` and no tests. A release pull request into `main` runs the same jobs, and their green run is the release's test gate.

In this public repository an agent does not run the full suite on its machine. It runs `make agent-check` (formatting, lint, type checks and the packaging checks) before every push, runs only the tests it is iterating on, such as `make tp TEST=<name>` or `.venv/bin/pytest tests/<file>.py`, then pushes, opens the pull request as a draft and takes the green CI on that draft as the validation. Once CI is green on the pull request's last head, the agent marks it ready with `gh pr ready` and lands it, since GitHub refuses to merge a draft. `make test` and `make agent-test` remain for a person who wants the whole suite locally.
