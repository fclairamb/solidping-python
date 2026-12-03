# AGENTS.md

Agent instructions for every coding agent. `CLAUDE.md` is a one-line `@AGENTS.md` stub: edit this file.

Official Python SDK for SolidPing (`../solidping`), published to PyPI as `solidping`.
The design is fixed by fclairamb/solidping#1117 and by the issue of this repo that implements it:
read them before changing the public surface.

## Rules

- Models and operations are generated from SolidPing's `openapi.yaml`, downloaded at the tag in
  `Makefile` (`SOLIDPING_VERSION`, bumped by Renovate). The client, resource attributes,
  pagination, retries and errors are a thin hand-written layer on top. Generated code is
  committed and never edited by hand: change the generator or its templates, then regenerate.
- Python 3.14 minimum. CI tests the minimum and the latest version.
- One runtime dependency at most (`httpx`). Synchronous only.
- Tests run against a real SolidPing server in test mode (the server image of `SOLIDPING_VERSION`),
  not a mock. The README quickstart runs unchanged in CI.
- Its versions do not follow the server's: own semver, own changelog, release-please
  (`release-type: python`). PR titles are conventional commits (the squash commit subject).
- A SolidPing bump releases the SDK only when the generated code changes: release-please ignores
  commits that touch only `Makefile` and `openapi/` (`exclude-paths`). Never put the server version
  in a generated file.
- Releases publish to PyPI by trusted publishing (`release-please.yml`, environment `pypi`): no
  token anywhere.

## Layout

- `openapi/openapi.yaml`: the spec at `SOLIDPING_VERSION` (committed, written by `make generate`).
- `scripts/generate.py`: the in-repo generator (plain classes, no runtime dependency). It writes
  `src/solidping/_generated/` (`models.py`, `operations.py`): never edited by hand.
- `src/solidping/`: the hand-written layer. `_client.py` (config, auth, `request()`),
  `_retry.py`, `_errors.py`, `_pagination.py`, `_model.py` (base of the generated models) and
  `resources/` (one module per resource; they call operations of the generated table by
  `operationId`).
- `tests/`: run against a real server; only `test_retry.py`, `test_pagination.py` and the offline
  parts of the other files use no server.
- `.github/workflows/`: `ci.yml`, `regenerate.yml` (regenerates a `solidping-bump` Renovate PR),
  `release-please.yml`, `pr-title.yml`.

## Commands

- `make generate`: download the spec of `SOLIDPING_VERSION` and regenerate. CI fails if the
  committed output differs.
- `make test-server`: start the server image in test mode in Docker on port 4000 (`TEST_PORT` to
  change it); `make test-server-stop` removes it.
- `make test`: `pytest` against it (`SOLIDPING_TEST_URL`, default `http://localhost:4000`). Without
  a server the tests that need one are skipped; CI sets `SOLIDPING_TEST_REQUIRED=1` so that they
  fail instead. The test-mode server seeds the org `test` and the user `test@test.com`
  (password `test`); the tests create a personal access token with them.
- `make lint`: `ruff check` and `ruff format --check`.
- The README Python samples are extracted and run unchanged by `tests/test_quickstart.py`: keep
  them runnable, and keep exactly the samples that test expects.
