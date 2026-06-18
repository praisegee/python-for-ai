# Pandas — Real Data Lives Here

Pandas is your hands. NumPy was numerical; pandas is *tabular*. It is also the most-asked library in data interviews. Mastery here pays compound interest.

## The two objects

### Series — a 1-D labeled array

```python
import pandas as pd
s = pd.Series([10, 20, 30], index=["a", "b", "c"], name="counts")
```

Think: a NumPy array plus an index. The index is what makes pandas alignment work — when you add two Series, pandas matches by label, not by position.

### DataFrame — a dict of Series sharing one index

```python
df = pd.DataFrame({
    "name": ["Ada", "Linus", "Grace"],
    "age": [36, 54, 42],
})
```

Columns are Series. Rows are positions in the shared index. Internally pandas stores columns as NumPy arrays (or Arrow arrays in newer versions), which is why most operations are fast.

## Loading data

```python
df = pd.read_csv("data.csv", parse_dates=["created_at"], dtype={"id": "int32"})
df = pd.read_parquet("data.parquet")           # 5-20x faster than CSV; preserves dtypes
df = pd.read_json("data.json", lines=True)     # JSONL
df = pd.read_sql("SELECT * FROM users", con)
```

**Rule:** use Parquet for any pipeline. CSV is for humans and emergencies.

## Indexing — the part everyone gets wrong

Pandas has four indexers and they are not interchangeable:

| Indexer  | Selects by | Use for                                    |
|----------|-----------|---------------------------------------------|
| `.loc`   | label     | The default. Almost always what you want.   |
| `.iloc`  | position  | When you literally need row N or column K.  |
| `.at`    | label     | Single scalar access (faster than `.loc`).  |
| `.iat`   | position  | Single scalar access by position.           |

```python
df.loc[0:2, "name"]            # rows with labels 0,1,2 — inclusive
df.iloc[0:2, 0]                # rows at positions 0,1 — exclusive end (NumPy semantics)
df.loc[df["age"] > 40, ["name", "age"]]
df.at[0, "age"]                # single value
```

**Trap:** `df[some_bool_series]` works. `df["age"] > 40` returns a Series of bools. Avoid chained indexing like `df[df.age > 40]["name"]` — pandas may not let you assign to it, and it's slower. Use `.loc`.

## Method chaining: the modern pandas style

```python
result = (
    df
    .query("age > 40")
    .assign(decade=lambda d: (d["age"] // 10) * 10)
    .groupby("decade", as_index=False)
    .agg(n=("name", "count"), avg=("age", "mean"))
    .sort_values("avg", ascending=False)
)
```

Each step takes a DataFrame and returns one. The whole pipeline is a single expression you can read top-to-bottom. This style is dramatically easier to debug than ten lines of `df = df[...]; df["x"] = ...; df = df.groupby(...)`.

## GroupBy: split-apply-combine

The single most important pandas idiom.

```python
df.groupby("region")["sales"].sum()                       # one stat per group
df.groupby(["region", "year"]).agg(
    revenue=("sales", "sum"),
    n=("order_id", "count"),
    big_orders=("sales", lambda s: (s > 1000).sum()),
)
df.groupby("region")["sales"].transform("mean")           # same shape as df, mean per group
```

- `.agg()` for one row per group.
- `.transform()` for "same shape as input, value-per-group filled in." Great for de-meaning, normalizing within group.
- `.apply()` is the slowest and most flexible — last resort.

## Joins

```python
pd.merge(orders, customers, how="left", on="customer_id")
pd.merge(a, b, how="inner", left_on="user_id", right_on="id", validate="one_to_one")
pd.concat([df_jan, df_feb, df_mar])                       # stack vertically
```

`validate=` is underused. It raises if your assumed cardinality is wrong — a much better error than silently exploded duplicates.

## Time series

```python
df = df.set_index("timestamp")
df.resample("D").mean()                                    # daily mean
df.rolling("7D").mean()                                    # 7-day rolling mean
df.shift(1)                                                # previous row's value
df["return"] = df["price"].pct_change()
```

Pandas time-series is a superpower for finance, ops, and analytics. Learn `resample`, `rolling`, `shift` and you handle 90% of time-based questions.

## Performance habits

- **Use vectorized ops, not `.apply(lambda)`.** `.apply()` is a Python loop.
- **Use `pd.Categorical` for repeated strings.** 10x memory reduction.
- **Use Parquet, not CSV, for storage.**
- **Read only the columns you need:** `pd.read_csv(..., usecols=[...])`.
- **Specify `dtype=` on read** when you know it — saves a second pass.
- **`copy=False`, `inplace=True`** are usually false economies. Pandas 2.x with copy-on-write makes them obsolete.
- **`df.eval("x + y > 10")`** for big expressions can be faster (uses numexpr).

## Common pitfalls

1. **SettingWithCopyWarning** — you're modifying a slice that's a view. Fix: use `.loc` directly, or `.copy()` explicitly.
2. **NaN handling** — `NaN != NaN`. Use `.isna()` / `.fillna()` / `.dropna()`. Forgetting this corrupts joins and aggregations.
3. **Dtype after read_csv** — pandas often makes columns `object` (Python strings) when you wanted `category` or `datetime`. Always inspect `df.dtypes`.
4. **Mixing index and column lookups** — `df["a"]` is a column, `df.loc["a"]` is a row label. Easy mistake.
5. **`groupby().apply()`** — almost always slower than `.agg()` or `.transform()`. Reach for it last.

## Problem-solving framing for data analysis

When given a CSV and a vague question ("what's going on with sales?"):

1. **Smell test.** `df.shape`, `df.dtypes`, `df.isna().sum()`, `df.head()`, `df.describe()`. Always.
2. **State the question precisely.** "Is revenue growing?" → "Is monthly revenue in 2024 higher than the same month in 2023, on average?"
3. **Pick the unit of analysis.** Customer? Order? Day? This is the row of your final dataframe.
4. **Reshape to that unit** via `groupby` + `agg`.
5. **Visualize at the answer layer.** Don't plot raw data when the question is about an aggregate.
6. **Sanity check the result.** Sum to known totals. Cross-check one row by hand.
7. **Write one sentence that a stakeholder would screenshot.** That's the final deliverable, not the chart.

## Self-tests

- Read a 1M-row CSV in under 5 seconds (Parquet, dtype hints, usecols).
- Without looking it up, decide when to use `.agg`, `.transform`, `.apply`.
- Pivot a long-format dataframe to wide and back (`pivot_table`, `melt`).
- Compute a 7-day rolling mean inside groups (e.g., per customer).
- Explain SettingWithCopyWarning and fix it.
- Write a method-chained pipeline that goes from raw CSV to final summary table in one expression.

## Practicals

1. `01_fundamentals.py` — Series, DataFrame, dtypes, indexing.
2. `02_groupby_and_joins.py` — split-apply-combine, merges, pivot/melt.
3. `case_study.py` — full EDA on a real dataset (tips) with visuals and findings. **This is the showcase one.**

## Resources

- Official docs: https://pandas.pydata.org/docs/
- "Python for Data Analysis", 3rd ed. (Wes McKinney, the creator) — definitive.
- "Modern Pandas" series by Tom Augspurger (free, online) — the chaining style.
- Practical: every Kaggle EDA notebook with >100 votes. Read them like literature.
