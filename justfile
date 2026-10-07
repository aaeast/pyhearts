run:
	uv run pyhearts

test:
	uv run pytest

check: test
	ruff check || true
	ty check || true

format:
	treefmt
