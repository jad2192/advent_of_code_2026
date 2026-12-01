lint:
	uv run flake8 --max-line-length 120 --extend-ignore E203,E741,E731 --exclude .venv .
	uv run mypy --exclude .venv .
	uv run isort -c --skip .venv .
	uv run black -l 120 --check --diff --exclude .venv .

fmt:
	uv run isort --skip .venv .
	uv run black -l 120 --exclude .venv .

test:
	uv run pytest .
