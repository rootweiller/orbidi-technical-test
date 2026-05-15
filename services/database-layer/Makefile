format_files = `find ./database_layer -name "*.py"`
lint_files = `find ./database_layer -name "*.py"`
DOCKER_COMPOSE = docker compose -f ./docker-compose.yml

help: ## Display this help screen.
	@grep -h -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-30s\033[0m %s\n", $$1, $$2}'

build: ## Build docker image
	$(DOCKER_COMPOSE) build

up: ## Run up docker containers
	$(DOCKER_COMPOSE) up -d

down:
	$(DOCKER_COMPOSE) down

rebuild:
	$(DOCKER_COMPOSE) up -d --build

restart:
	$(DOCKER_COMPOSE) restart

clean:
	$(DOCKER_COMPOSE) down -v --remove-orphans --rmi all

format: ## Format all project files
	- add-trailing-comma $(format_files)
	- pyformat -i $(format_files)
	- isort -rc database_layer

typecheck:
	mypy --non-interactive --install-types database_layer

lint: ## Run flake8 checks on the project.
	flake8 $(lint_files)
	make typecheck

migrate: ## Create a new migration revision
	@echo "Creating a new migration revision: '$(description)'"
	@alembic revision --autogenerate -m "$(description)"

upgrade: ## Sync migrations
	@alembic upgrade head

downgrade: ## Rollback migration
	@alembic downgrade -1

test:
	pytest tests -o python_files="*_test.py"

