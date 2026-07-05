.PHONY: install playground run test clean

install:
	uv sync

playground:
	uv run adk web app --host 127.0.0.1 --port 18081 --reload_agents

run:
	uv run adk web app --host 127.0.0.1 --port 18081

test:
	uv run pytest

clean:
	rm -rf .venv __pycache__ .adk .pytest_cache .ruff_cache
