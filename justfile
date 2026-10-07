run:
	uv run pyhearts

test:
	uv run pytest

check: test
	ruff check
	ty check
