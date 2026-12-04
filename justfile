run:
	uv run pyhearts

test:
	uv run pytest --cov

check: test
	ruff check || true
	ty check || true

format:
	treefmt
