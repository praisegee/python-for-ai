# Python for AI — From Zero to Hireable

This is a self-paced curriculum for becoming a working AI/ML/data engineer in Python. It is opinionated, code-first, and oriented toward the things employers actually pay for.

## Mindset

You are not memorizing APIs. You are building three things at once:

1. **Mental models** — how the tool actually works under the hood. When a bug appears, mental models tell you where to look.
2. **Problem-solving reps** — picking the right tool, breaking the problem down, validating the answer.
3. **A communication layer** — turning a notebook into a story a non-technical stakeholder can act on. This is the part juniors skip and the part that gets promotions.

Every section ends with checkpoints: "you can do these without looking it up." If you cannot, redo the practicals.

## Curriculum order

| # | Module             | Why it sits here                                                |
|---|--------------------|-----------------------------------------------------------------|
| 1 | Modern Python      | Type hints, dataclasses, pattern matching, stdlib essentials.   |
| 2 | NumPy              | Foundation for everything numeric. Arrays, broadcasting.        |
| 3 | Pandas             | Real data lives in dataframes. EDA muscle.                      |
| 4 | Matplotlib         | The base layer for every chart you will ever make.              |
| 5 | Seaborn            | Statistical charts in one line; pairs with pandas.              |
| 6 | Scikit-learn       | Classical ML. 80% of business ML problems stop here.            |
| 7 | TensorFlow / Keras | Deep learning. Images, text, sequences.                         |
| 8 | FastAPI            | Ship a model behind an HTTP API. Production posture.            |
| 9 | Streamlit          | Show stakeholders a live demo without learning React.           |
|   | Capstone           | One end-to-end project tying it all together.                   |

FastAPI and Streamlit are at the end on purpose: they have little value until you have a model worth serving.

## How to use this repo

Each module has:

- `README.md` — concept-first notes. Read it. Mark the lines you don't understand and come back after the practicals.
- `practicals/*.py` — runnable scripts. Type them out by hand the first time. Do not copy-paste.
- A short list of self-tests at the end of each README.

Time budget: aim for 1–2 weeks per module if you study daily. The whole thing in 3 months is realistic.

## Setup — with uv

This project uses **uv** (https://docs.astral.sh/uv), a fast, modern Python package and project manager from Astral. It replaces `pip`, `pip-tools`, `virtualenv`, `pyenv`, and `poetry` with a single binary written in Rust. If you have never used it, the explanation lives in `01-modern-python/README.md`.

Install uv once (you only do this on a new machine):

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh    # macOS / Linux
# or: pip install uv
```

Then, in this repo:

```bash
uv sync          # creates .venv, installs everything from pyproject.toml + uv.lock
uv run python    # opens a REPL with the project venv active
```

To run a practical script:

```bash
uv run python 02-numpy/practicals/01_fundamentals.py
```

To run the FastAPI app:

```bash
uv run uvicorn --app-dir 08-fastapi/practicals hello:app --reload
```

To run Streamlit:

```bash
uv run streamlit run 09-streamlit/practicals/01_basics.py
```

Streamlit takes file paths directly, so the digit-prefixed practical filenames are fine.

To add a new dependency:

```bash
uv add polars                     # adds to [project.dependencies]
uv add --group dev pytest-mock    # adds to the dev group
```

You do not need to activate the venv manually. `uv run` does it for you.

## How to present this work when applying for jobs

Recruiters skim. The first 10 seconds of your portfolio decide if they read further.

1. **Pin one capstone project** — the one in `capstone/` is designed for this. End-to-end is more impressive than three half-finished notebooks.
2. **Write a 1-page case study per project** — problem, data, approach, result, what you would do next with more time. Numbers, not adjectives.
3. **Record a 2-minute Loom** of you using the Streamlit demo. Most candidates do not do this. It is unreasonably effective.
4. **Read your code aloud before pushing**. If you can't explain a line, delete or rewrite it. Interviewers ask "why this and not that?" — your README must already answer it.

See `problem-solving/README.md` for the deeper communication playbook.

## Job-readiness checklist

Tick these honestly. If half are unchecked, you are not ready and that's fine — keep going.

- [ ] I can write modern, typed Python without reaching for legacy idioms.
- [ ] I can load a messy CSV and produce a clean summary without Stack Overflow.
- [ ] I can explain broadcasting and write a vectorized solution to a loop-y problem.
- [ ] I can pick the right chart for a stakeholder question and defend the choice.
- [ ] I can train a classifier, evaluate it correctly, and explain *why* I chose those metrics.
- [ ] I know what data leakage is and have caught it in my own pipeline.
- [ ] I can wrap a model in FastAPI and explain what happens between a curl request and a response.
- [ ] I have one project I can demo, with code and a written narrative.

When all are ticked, start applying.
