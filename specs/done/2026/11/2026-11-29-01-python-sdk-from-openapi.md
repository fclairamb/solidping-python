---
model: sonnet
effort: high
pr: batch
automerge: false
---

# Build the first Python SDK, generated from SolidPing's OpenAPI spec, with a thin hand-written client on top

GitHub Issue: https://github.com/fclairamb/solidping-python/issues/4

## Source

Florent filed #4 as the Python part of fclairamb/solidping#1117 (full cross-language design).
The issue is the authoritative target: its code samples must run unchanged, its rules
(one client object, one attribute per resource, typed results with `to_dict()`, `list` hiding
pagination, one exception hierarchy, default retries and timeout, `request()` escape hatch,
forward compatibility, `User-Agent`, `SOLIDPING_LOG=debug`, `httpx` only, synchronous) and its
decisions (`httpx`; first scope: checks, incidents, status pages, maintenance windows,
channels) are settled. Read the issue body in full before starting: this spec does not restate
every rule, it maps them onto the repository and the API.

## Problem

The repository is only a bootstrap (`git log`: `bootstrap the repository`, `add specs/todos`):
`LICENSE`, `README.md` (target quickstart, "not published yet"), `release-please-config.json`
(`release-type: python`, `initial-version: 0.1.0`), `.github/renovate.json` (custom regex
manager on `Makefile`'s `SOLIDPING_VERSION`), `.github/workflows/pr-title.yml` and
`.github/workflows/release-please.yml` (builds with `uv build`, publishes to PyPI by trusted
publishing, environment `pypi`). There is no `pyproject.toml`, no `Makefile`, no package, no
tests and no CI workflow: nothing the issue asks for exists yet.

API facts that shape the work (`server/internal/app/openapi/openapi.yaml` of
fclairamb/solidping at v0.59.0, the latest release, 20.7k lines, 321 operations):

- Resource paths: checks `:1765` (`listChecks`, query `status`, `labels`, `with`, `internal`,
  `sort`), check by uid `:2087` (`getCheck`), run now `:3035`; incidents `:4240`
  (`listIncidents`, query `state`, `kind`, `cursor`, `size`, `order`), incident `:4420`,
  acknowledge is `POST .../incidents/{uid}/ack` `:4500` (also `unack`, `snooze`, `unsnooze`,
  `resolve`); channels `:5151`/`:5206`; status pages `:6819`/`:6867`; maintenance windows
  `:8307`/`:8365`.
- Pagination is an opaque keyset cursor (`:3340`): pass `pagination.cursor` back verbatim; a
  page always returns a cursor, even the last one, so the iterator must stop on an empty or
  short page, not on a missing cursor.
- Error shape `Error` (`:11462`): `title`, `code` (enum of `NOT_FOUND`, `VALIDATION_ERROR`,
  `CHECK_NOT_FOUND`...), `detail`, `fields` (`ValidationErrorField`, for `VALIDATION_ERROR`).
  The `code` enum must not be closed on the client side: an unknown code must still map by
  HTTP status.
- `PUT /checks/{slug}` (`:2049`, `upsertCheck`) and `GET /checks/{checkUid}` (`:2087`) are the
  same path template with different parameter names; some generators reject or merge that.
- Test mode is `SP_RUN_MODE=test` (`server/internal/config/config.go:2729`). The server image
  is published on `ghcr.io/fclairamb/solidping` (`.github/workflows/ci.yml:11-12`).

## Why a spec

- New public API surface designed from scratch (the whole package).
- Far beyond ~4 files / ~150 lines: generator, templates, client layer, CI, tests, packaging.
- A design decision left to the implementer: the generator and how its output is wrapped.

## Proposal

1. **Packaging.** `pyproject.toml`: name `solidping`, `requires-python = ">=3.14"`,
   one dependency `httpx`, version `0.1.0` (release-please bumps it), build backend compatible
   with `uv build` (`hatchling`). `src/solidping/` layout, `py.typed`. Dev dependencies
   (`pytest`, `ruff`, the generator) in a dependency group, run through `uv`.
2. **`Makefile`.** Exactly the issue's block
   (`# renovate: datasource=github-releases depName=fclairamb/solidping` then
   `SOLIDPING_VERSION = v0.59.0`, matching the regex in `.github/renovate.json`), plus targets
   `generate` (download `openapi.yaml` at that tag into `openapi/openapi.yaml`, run the
   generator into `src/solidping/_generated/`, format it), `lint`, `test`, `test-server`
   (start the server image in test mode in Docker).
3. **Generation.** Generate models (and the operation metadata needed: path, method,
   parameters) from the spec into `src/solidping/_generated/`, committed, with a header
   saying it is generated. Models are plain classes with the API field names as attributes,
   built from dicts, keeping unknown fields (`to_dict()` returns them), with enums typed as
   `str` plus known values so `x-gopher` passes. No runtime dependency beyond `httpx`: a
   dataclass/plain-class template, not pydantic. See open question 1 for the generator.
4. **Hand-written layer** in `src/solidping/`:
   - `_client.py`: `SolidPing(url=None, org=None, token=None, timeout=30, max_retries=2)`;
     env fallback `SOLIDPING_URL` (default `https://solidping.io`), `SOLIDPING_ORG`,
     `SOLIDPING_TOKEN`; one `httpx.Client`; `Authorization: Bearer`; `User-Agent:
     solidping-python/<version>` (from `importlib.metadata`); `request(method, path, body=None,
     params=None)` returning the decoded JSON; `SOLIDPING_LOG=debug` logs method, path and
     status through `logging`, never the token. Context manager and `close()`.
   - `_retry.py`: 2 retries by default with exponential backoff and jitter on connection
     errors, timeouts, 429 and 5xx; 429 honours `Retry-After` (seconds); `POST` retried only on
     429; `max_retries=0` disables.
   - `_errors.py`: `SolidPingError` base, `APIError(status, code, title, detail, fields)` and
     the subclasses `NotFoundError` (404), `AuthenticationError` (401),
     `PermissionDeniedError` (403), `ValidationError` (400, 422), `ConflictError` (409),
     `RateLimitError` (429), `APIConnectionError` and `APITimeoutError` (subclass of the
     connection error). Exported at the package top level.
   - `_pagination.py`: an iterator following `pagination.cursor` and unwrapping `data`, ending
     on an empty page or when the cursor does not move (see the cursor semantics above).
   - `resources/`: `checks`, `incidents`, `status_pages`, `maintenance_windows`, `channels`,
     each with `list(**query)`, `get(id)`, `create(**body)`, `update(id, **body)`,
     `delete(id)` where the API has them, plus actions: `checks.run_now`,
     `incidents.acknowledge` (maps to `/ack`), and the other incident actions the API exposes
     (`unacknowledge`, `snooze`, `unsnooze`, `resolve`). Keyword arguments are the API field
     names unchanged (camelCase stays camelCase if the API uses it). The org is injected, never
     an argument.
5. **CI** (`.github/workflows/ci.yml`): on PR and `main`, matrix Python 3.14 and the latest
   release; `ruff check`, `ruff format --check`; a job service running
   `ghcr.io/fclairamb/solidping:<SOLIDPING_VERSION>` with `SP_RUN_MODE=test`; create a token
   against it (see To verify) and run `pytest`, including the README quickstarts extracted and
   executed unchanged. `uv build` to check packaging.
6. **Renovate bump flow.** In the same workflow (or `regenerate.yml`), on a PR labelled
   `solidping-bump` (label set by `.github/renovate.json`): run `make generate`, commit and
   push the result to the PR branch when it changed (with `CI_PAT` so CI reruns), then the
   tests run against the new image.
7. **Docs.** README: install, the three quickstarts of the issue, configuration, errors,
   retries, `request()`, debug logging. Drop "not published yet" only after the first PyPI
   release. `AGENTS.md`: the layout (`_generated/` never edited by hand), `make generate`,
   how to run tests locally.
8. **Release.** Nothing to change in `release-please.yml`; the first release PR will be
   `chore(release): v0.1.0`. The PyPI trusted publisher (project `solidping`, workflow
   `release-please.yml`, environment `pypi`) is Florent's to add on pypi.org: say so in the PR.

## Tests

- `tests/test_quickstart.py`: the README samples, run unchanged against the test-mode server
  (create a check, list `status="down"`, acknowledge active incidents, explicit config,
  `NotFoundError` on `checks.get("missing")`, `request("GET", ".../regions")`).
- `tests/test_resources.py`: CRUD round trip for each of the five resources against the server;
  `list` crossing at least two pages (small `size`) and stopping on the last page.
- `tests/test_errors.py`: 401 with a bad token -> `AuthenticationError`; 404 -> `NotFoundError`
  with `code`, `title`; invalid body -> `ValidationError` with `fields`; unknown error code
  still maps by status.
- `tests/test_retry.py` (with an `httpx.MockTransport`, the only place without the real server,
  since a server cannot be made to fail on demand): 503 then 200 retried; `POST` on 503 not
  retried; 429 with `Retry-After` waits; `max_retries=0` makes one call; connection error ->
  `APIConnectionError` after the retries.
- `tests/test_models.py`: unknown response field kept in `to_dict()`; unknown enum value
  (`x-gopher`) accepted.
- Logging: `SOLIDPING_LOG=debug` logs requests and never contains the token.

## To verify

- How to get a token against a test-mode server in CI: does test mode seed a user/org/token, or
  must the job log in and create a personal access token through the API first?
- The exact image name and tag format on ghcr.io (`v0.59.0` or `0.59.0`) and whether it runs
  with SQLite and no other dependency.
- How the chosen generator handles the `/checks/{slug}` vs `/checks/{checkUid}` template clash
  and the spec's OpenAPI version.
- Whether `checks.get` accepts a slug (the issue samples call `sp.checks.get("missing")` and
  the dependencies endpoint documents "uid or slug" at `:3216`).

## Open questions

1. **Which generator?** Recommended: a small in-repo generator (`scripts/generate.py`, Jinja-free
   string templates or `datamodel-code-generator` with a dataclass output) that emits plain
   models plus an operation table, because it keeps the runtime at `httpx` only, keeps unknown
   fields and open enums by construction, and matches the "thin layer" rule. Trade-off: more
   code to own than `openapi-python-client` or `openapi-generator`, whose outputs need
   `attrs`/`pydantic`/`urllib3` and a wrapping layer to hide their surface.

## Resolved open questions

1. **Which generator?** Use a small in-repo generator (`scripts/generate.py`) that emits plain
   models plus an operation table, so the runtime depends on `httpx` only and unknown fields and
   open enum values are kept by construction. Do not use `openapi-python-client` or
   `openapi-generator`. (autopilot: recommended answer)

## Closing the issue

This spec closes #4. The implementing PR body **must** carry a `Closes #4` line so the
squash-merge closes it. When the spec is archived to `specs/done/`, verify the issue is closed
and, if the merge did not close it, close it by hand:

    gh issue close 4 --comment "Implemented by <PR or commit>; spec: <archived spec path>"
