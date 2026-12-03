# renovate: datasource=github-releases depName=fclairamb/solidping
SOLIDPING_VERSION = v0.64.0

# The container image tag has no leading "v".
SOLIDPING_IMAGE = ghcr.io/fclairamb/solidping:$(patsubst v%,%,$(SOLIDPING_VERSION))
SPEC_URL = https://raw.githubusercontent.com/fclairamb/solidping/$(SOLIDPING_VERSION)/server/internal/app/openapi/openapi.yaml
TEST_PORT ?= 4000

.PHONY: generate lint test test-server test-server-stop

# Download the OpenAPI spec at SOLIDPING_VERSION and regenerate src/solidping/_generated/.
generate:
	mkdir -p openapi
	curl -fsSL $(SPEC_URL) -o openapi/openapi.yaml
	uv run python scripts/generate.py openapi/openapi.yaml src/solidping/_generated
	uv run ruff format src/solidping/_generated

lint:
	uv run ruff check .
	uv run ruff format --check .

# Start the server image of SOLIDPING_VERSION in test mode (seeds org "test", user test@test.com
# with password "test") and wait until it is healthy.
test-server:
	docker rm -f solidping-test >/dev/null 2>&1 || true
	docker run -d --name solidping-test -p $(TEST_PORT):4000 \
		-e SP_RUNMODE=test \
		-e SP_SERVER_RATE_LIMITING_REQUESTS_PER_MINUTE=0 \
		-e SP_SERVER_RATE_LIMITING_MAX_CONCURRENT=0 \
		$(SOLIDPING_IMAGE)
	for i in $$(seq 60); do curl -sf http://localhost:$(TEST_PORT)/api/mgmt/health >/dev/null && exit 0; sleep 2; done; \
		docker logs solidping-test; exit 1

test-server-stop:
	docker rm -f solidping-test

# Needs the server of `make test-server` (SOLIDPING_TEST_URL, default http://localhost:4000).
test:
	uv run pytest
