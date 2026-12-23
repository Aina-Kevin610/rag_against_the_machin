PY = uv run python

run:install
	$(PY) -m src

install:
	uv sync

clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +

debug: install
	$(PY) -m pdb src/__main__.py