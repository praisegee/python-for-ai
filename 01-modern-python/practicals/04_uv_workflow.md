# uv cheat-sheet

Print this. Tape it next to your monitor for a week.

## One-time per machine

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh   # macOS / Linux
# Windows PowerShell:
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Verify:

```bash
uv --version
uv python list                # what CPython versions are installed/available
uv python install 3.12        # download one
```

## Starting a project

```bash
uv init my-app                # scaffolds pyproject.toml + .python-version
cd my-app
uv add fastapi pandas         # adds deps and installs them
uv add --group dev pytest ruff
```

The lockfile (`uv.lock`) is created automatically. Commit it alongside `pyproject.toml`.

## Working in an existing project (this repo)

```bash
uv sync                       # one command — venv + install everything locked
```

That's it. `.venv/` now exists.

## Running things

You almost never activate the venv. Instead:

```bash
uv run python                 # REPL
uv run python script.py       # any script
uv run pytest                 # tooling
uv run uvicorn app.main:app --reload
uv run streamlit run dashboard.py
```

`uv run` ensures the command sees the project's deps.

## Adding / removing deps

```bash
uv add polars                 # default group (runtime)
uv add "torch>=2.3"           # pin a floor
uv add --group dev pytest-cov # dev-only
uv remove polars              # opposite
uv tree                       # show the resolved tree
uv lock --upgrade             # bump everything within constraints
uv lock --upgrade-package numpy
```

## Ephemeral tools (like pipx)

```bash
uvx ruff check .              # run a CLI tool in an isolated environment
uvx --python 3.13 jupyter lab # pin tool's Python version
```

## When something goes wrong

```bash
uv cache clean                # nuke the global cache
rm -rf .venv && uv sync       # rebuild the venv from the lockfile
uv lock --refresh             # re-resolve, even if lockfile looks valid
```

## Common questions

**"Should I commit `.venv/`?"** No.
**"Should I commit `uv.lock`?"** Yes. Always.
**"Where is the venv?"** `./.venv`. uv puts it in the project root.
**"How do I install in editable mode?"** `uv pip install -e .` works, but in a real project the package is already importable from the source — you don't need to.
**"Can I use this with pyenv?"** You don't need pyenv anymore. `uv python install` and `uv python pin` replace it.
