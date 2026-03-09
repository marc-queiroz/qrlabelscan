.PHONY: install lint format typecheck test run-example

install:
	python -m pip install -e .[dev]
	pre-commit install

lint:
	ruff check .

format:
	ruff format .

typecheck:
	mypy src

test:
	pytest -q

run-example:
	python examples/generate_example_image.py
	qrlabelscan scan examples/generated/example-single-qr.png --output-dir examples/generated --verbose
