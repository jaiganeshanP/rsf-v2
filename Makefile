SHELL := /bin/zsh
COMPOSE := docker compose
VENV_BIN := backend/.venv/bin

.PHONY: up down logs migrate import test test-backend test-frontend gen-api

up:
	$(COMPOSE) up -d --build

down:
	$(COMPOSE) down

logs:
	$(COMPOSE) logs -f

migrate:
	cd backend && .venv/bin/alembic upgrade head

import:
	cd backend && .venv/bin/python -m app.importer data/Role_Skill_Framework_3_Companies_3_Domains_Readable_v3_1.xlsx

gen-api:
	cd backend && .venv/bin/python -c "import json; from app.main import app; open('openapi.json', 'w').write(json.dumps(app.openapi(), indent=2))"
	cd frontend && npm run gen:api

test: test-backend test-frontend

test-backend:
	cd backend && .venv/bin/pytest -v

test-frontend:
	cd frontend && npx tsc --noEmit && npm run lint && npm run build
