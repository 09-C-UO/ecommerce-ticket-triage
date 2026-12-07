.DEFAULT_GOAL := help
.PHONY: help install format lint typecheck test check up down

COMPOSE := docker compose --file deploy/compose/compose.yaml
DOCKER_RUN := docker run --rm --volume "$(CURDIR)":/workdir:ro --workdir /workdir
MARKDOWNLINT_IMAGE := davidanson/markdownlint-cli2:v0.24.2@sha256:c768e94d8bb161c449bde28f60656929ca1f02c3010a405f65c9cac71563a889
LYCHEE_IMAGE := lycheeverse/lychee:0.24.2@sha256:e2d19e57cf6ab037026f20b8e449a1f30d9d7f81eef4194763aab2eab20bd28d

help: ## Show this list of commands
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

install: ## Install every deployable's dependencies and the dev tools
	uv sync --all-extras

format: ## Format the code and apply safe lint fixes
	uv run ruff format .
	uv run ruff check --fix .

lint: ## Check code style, Markdown and documentation links
	uv run ruff check .
	uv run ruff format --check .
	$(DOCKER_RUN) $(MARKDOWNLINT_IMAGE)
	$(DOCKER_RUN) $(LYCHEE_IMAGE) --offline --include-fragments --no-progress docs README.md CONTRIBUTING.md CHANGELOG.md

typecheck: ## Check types with mypy in strict mode
	uv run mypy

test: ## Run tests, architecture contracts included
	uv run pytest

check: lint typecheck test ## Run every check of the Definition of Done

up: ## Start Postgres and RabbitMQ, and wait until they are healthy
	$(COMPOSE) up --detach --wait

down: ## Stop Postgres and RabbitMQ, keeping their data
	$(COMPOSE) down
