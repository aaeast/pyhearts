set unstable
set lists

run: sync-deps
	uv run pyhearts

test *flags: sync-deps
	uv run pytest --cov {{flags}}

check: test sync-deps
	ruff check || true
	ty check || true

format: sync-deps
	treefmt

[script]
[cache(inputs = ["flake.lock", "uv.lock"])]
sync-deps:
	echo "::group::Fetch Nix devshell"
	nix develop -c true
	echo "::endgroup::"
	echo "::group::Fetch Python dependencies"
	nix develop -c uv sync --dev
	echo "::endgroup::"
