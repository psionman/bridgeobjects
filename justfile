list:
    just --list

test *args:
    uv run -m pytest {{args}}
