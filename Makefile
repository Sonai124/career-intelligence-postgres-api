up:
	docker compose up --build

down:
	docker compose down -v

migrate:
	alembic upgrade head

seed:
	python scripts/seed_data.py
	python scripts/create_views.py

test:
	pytest -q