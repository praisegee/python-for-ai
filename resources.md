# Resources

A short, vetted list. There is too much content on the internet — these are the ones that compound.

## Books (in priority order)

1. **"Python for Data Analysis", 3rd ed.** — Wes McKinney (creator of pandas). The definitive pandas book. Read chapters 5–11 first.
2. **"Hands-On Machine Learning with Scikit-Learn, Keras, and TensorFlow", 3rd ed.** — Aurélien Géron. The standard text for going from zero to a working ML engineer.
3. **"Fluent Python", 2nd ed.** — Luciano Ramalho. The deep book on Python itself. Read it the year after you're comfortable.
4. **"Designing Data-Intensive Applications"** — Martin Kleppmann. Not Python-specific. The book engineers reference forever.
5. **"Storytelling with Data"** — Cole Knaflic. Short, transforms how you present.
6. **"Architecture Patterns with Python"** — Percival & Gregory. How to structure non-trivial services.
7. **"Deep Learning with Python", 2nd ed.** — François Chollet. The Keras book, by Keras's author.

## Free books / online

- **"Introduction to Statistical Learning" (ISLP, Python ed.)** — https://www.statlearning.com — the math behind classical ML.
- **"Fundamentals of Data Visualization"** — Claus Wilke — https://clauswilke.com/dataviz/ — the chart-choice book.
- **"From Python to NumPy"** — Nicolas Rougier — small, brilliant.
- **"Mathematics for Machine Learning"** — Deisenroth et al. — https://mml-book.github.io — linear algebra / calc / probability needed for ML.

## Official docs (the most underrated resource)

- Python: https://docs.python.org/3/
- uv: https://docs.astral.sh/uv/
- NumPy: https://numpy.org/doc/stable/
- pandas: https://pandas.pydata.org/docs/
- matplotlib: https://matplotlib.org/stable/
- seaborn: https://seaborn.pydata.org/
- scikit-learn: https://scikit-learn.org/stable/user_guide.html — one of the best user guides anywhere
- TensorFlow guide: https://www.tensorflow.org/guide
- Keras: https://keras.io
- FastAPI: https://fastapi.tiangolo.com — exceptionally well-written
- Streamlit: https://docs.streamlit.io
- Pydantic: https://docs.pydantic.dev

## Courses (free or near-free)

- **fast.ai's "Practical Deep Learning for Coders"** — https://course.fast.ai — top-down, PyTorch, the best DL course.
- **Andrew Ng's "Machine Learning Specialization"** (Coursera) — fundamentals.
- **Andrew Ng's "Deep Learning Specialization"** — for the math.
- **CS50's "Introduction to AI with Python"** (Harvard) — free on edX.
- **Hugging Face NLP course** — https://huggingface.co/learn/nlp-course — best modern NLP tutorial.

## YouTube channels

- **3Blue1Brown** — math visualizations. Watch "Essence of Linear Algebra" before any DL.
- **StatQuest with Josh Starmer** — statistics and ML, explained gently.
- **Sentdex** — Python applied to many domains; uneven but useful for breadth.
- **Two Minute Papers** — for keeping current.
- **Hamel Husain's talks** — practical ML engineering.

## Datasets to practice with

- **Kaggle** — https://kaggle.com — free, dataset + competition + notebooks. The Titanic, Spaceship Titanic, and House Prices comps are the right warmups.
- **UCI ML Repository** — https://archive.ics.uci.edu/ml — classical datasets, well-cited.
- **Hugging Face Datasets** — https://huggingface.co/datasets — strong for NLP, growing for tabular and audio.
- **OpenML** — https://openml.org — programmatically accessible from scikit-learn (`fetch_openml`).
- **Google Dataset Search** — https://datasetsearch.research.google.com

## Communities

- **r/MachineLearning** — research-leaning.
- **r/learnmachinelearning** — beginner-friendly.
- **Hugging Face forums** — for transformers / NLP.
- **Locally-Optimistic Slack** — analytics engineering.
- **MLOps Community Slack** — production ML.
- **Twitter/X** — follow Jeremy Howard, Sebastian Raschka, Chip Huyen, Sebastian Ramirez (FastAPI), Wes McKinney. Curate aggressively.

## Newsletters

- **The Batch** by Andrew Ng — weekly, well-edited.
- **Import AI** by Jack Clark — research roundup.
- **Data Elixir** — practical analytics + ML.
- **Ahead of AI** by Sebastian Raschka — deeper technical pieces.

## Tools to know exist (and pick up later)

- **Polars** — pandas-like, faster, written in Rust. The future for big in-memory data.
- **DuckDB** — embeddable analytics SQL engine. Reads parquet faster than pandas.
- **XGBoost / LightGBM / CatBoost** — gradient boosting. Often beat sklearn on tabular.
- **Optuna** — Bayesian hyperparameter optimization.
- **MLflow / Weights & Biases** — experiment tracking.
- **Hugging Face Transformers / Datasets** — modern NLP and vision.
- **LangChain / LlamaIndex** — LLM application frameworks.
- **DVC** — data version control for ML.
- **Great Expectations / Pandera** — data validation.

## Practice routines

- **One Kaggle competition per month, fully written up.** Even if you finish in the bottom half, the writeup is the artifact.
- **One LeetCode/HackerRank problem per day for 30 days** — focused on arrays, hashmaps, two pointers. Calibrates speed at the keyboard.
- **One open-source contribution** — even a docs fix to pandas or scikit-learn. The PR conversation alone teaches more than a week of reading.

## A taste rule

Trust people who *ship*. Distrust hot takes. The signal is: "here's the code, here's the data, here's the result." If you can't tell what someone has actually done, move on.
