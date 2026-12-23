PY = uv run python
ADD = uv add

run:install
	@$(PY) -m src

install:
	@uv sync
	@$(ADD) flake8
	@$(ADD) mypy
	@$(ADD) pydantic
	@$(ADD) fire

clean:
	@find . -type f -name "*.pyc" -delete
	@find . -type d -name "__pycache__" -exec rm -rf {} +
	@find . -type d -name ".mypy_cache" -exec rm -rf {} +

lint:install
	@$(PY) -m flake8 src/
	@$(PY) -m mypy src/ --warn-return-any \
--warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs \
--check-untyped-defs

debug: install
	@$(PY) -m pdb src/__main__.py
