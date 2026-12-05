list:
    just --list

test arg1="" arg2="" arg3="":
    uv run -m pytest {arg1} {arg2} {arg3}
