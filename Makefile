.PHONY: setup up down build logs shell dbshell migrate migrations superuser test lint format celery-ping fe-logs fe-lint fe-typecheck fe-install

DC = docker compose
RUN = $(DC) run --rm web

setup:            ## First-time setup: create .env and build images
	@test -f .env || cp .env.example .env
	$(DC) build

up:               ## Start everything (web, worker, beat, postgres, redis)
	$(DC) up -d

down:
	$(DC) down

build:
	$(DC) build

logs:
	$(DC) logs -f web worker beat frontend

shell:            ## Django shell
	$(RUN) python manage.py shell

dbshell:
	$(DC) exec db psql -U reboot -d reboot

migrations:
	$(RUN) python manage.py makemigrations

migrate:
	$(RUN) python manage.py migrate

superuser:
	$(RUN) python manage.py createsuperuser

test:
	$(RUN) pytest

lint:
	$(RUN) ruff check .
	$(RUN) ruff format --check .

format:
	$(RUN) ruff check --fix .
	$(RUN) ruff format .

celery-ping:      ## Check the Celery worker answers
	$(DC) exec web python manage.py shell -c "from core.tasks import ping; print(ping.delay().get(timeout=10))"

fe-logs:          ## Front-end (Next.js) logs
	$(DC) logs -f frontend

fe-install:       ## Re-install front-end packages (after changing package.json)
	$(DC) run --rm frontend npm install

fe-lint:
	$(DC) run --rm frontend npm run lint

fe-typecheck:
	$(DC) run --rm frontend npm run typecheck
