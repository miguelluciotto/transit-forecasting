.PHONY: setup data features train test lint clean

setup:
	uv sync

data:
	uv run python -m src.ingest

features:
	uv run python -m src.features

train:
	uv run python -m src.train

test:
	uv run pytest -v

lint:
	uv run ruff check src tests

clean:
	rm -rf data/processed/*.duckdb artifacts/*.pkl artifacts/*.json
