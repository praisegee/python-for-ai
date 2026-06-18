# Seaborn — Statistical Charts with Less Typing

Seaborn is matplotlib with sensible defaults and statistical primitives built in. If you already understand matplotlib (you should), seaborn becomes the fast way to ask common questions about a dataframe without writing 30 lines of `ax.something`.

## When to use which

| Library    | When to use                                            |
|------------|--------------------------------------------------------|
| matplotlib | You need precise control. You're writing a custom chart for a slide. |
| seaborn    | You want statistical defaults: regression line, KDE, box, violin, pair grid. Operates on a DataFrame. |
| plotly     | The chart must be interactive (hover, zoom in a browser). |
| pandas `.plot()` | Quickly sanity-check a column. Throwaway. |

A common pattern: use seaborn to *get the chart shape right*, then drop down to the underlying Axes object and tweak with matplotlib for the final polish.

```python
import seaborn as sns
ax = sns.scatterplot(data=df, x="bill", y="tip", hue="sex")
ax.set_title("Final, polished title")
ax.spines[["top", "right"]].set_visible(False)
```

## Two function families

### Axes-level

`scatterplot`, `lineplot`, `histplot`, `kdeplot`, `boxplot`, `violinplot`, `barplot`, `heatmap` — each draws onto one `Axes`. They return that Axes. Use these inside a `fig, ax = plt.subplots()` you control.

### Figure-level

`relplot` (relational), `displot` (distribution), `catplot` (categorical), `lmplot` (regression), `pairplot`, `jointplot` — each creates its own Figure with one or more facets. Use `col=` and `row=` to split into small multiples by category.

```python
sns.relplot(
    data=df, kind="scatter", x="bill", y="tip",
    col="time", row="sex", hue="smoker", height=3,
)
```

That single call is six panels. Equivalent matplotlib is dozens of lines.

**Rule:** axes-level for tight integration; figure-level for fast multi-panel exploration.

## The core chart types

```python
sns.set_theme(style="whitegrid", context="talk")   # do this once, top of script

# Distributions
sns.histplot(data=df, x="tip_pct", kde=True)
sns.boxplot(data=df, x="day", y="tip_pct")
sns.violinplot(data=df, x="day", y="tip_pct", hue="sex", split=True)

# Relationships
sns.scatterplot(data=df, x="bill", y="tip", hue="sex", size="size")
sns.regplot(data=df, x="bill", y="tip")
sns.lmplot(data=df, x="bill", y="tip", col="time")

# Categorical
sns.barplot(data=df, x="day", y="tip_pct", estimator="mean", errorbar="se")
sns.countplot(data=df, x="day")

# Multivariate
sns.pairplot(df, hue="sex")             # scatter matrix
sns.heatmap(df.corr(numeric_only=True), cmap="RdBu_r", center=0, annot=True)
```

## Themes and palettes

```python
sns.set_theme(style="whitegrid", palette="Set2", context="talk")
```

`context="talk"` is the right default for slides: bigger text. `"paper"` for journals, `"notebook"` for Jupyter.

Palettes:

- `"deep"`, `"muted"`, `"pastel"`, `"dark"` — qualitative.
- `"viridis"`, `"rocket"`, `"mako"` — sequential.
- `"coolwarm"`, `"vlag"`, `"icefire"` — diverging.

Don't customize palettes until you've used the defaults enough to feel their limits.

## Best practices

- **One question per chart.** Don't pack 5 hues, 3 sizes, and 2 columns. Split into facets.
- **Title states the finding**, not the variables.
- **Drop down to matplotlib for polish.** Seaborn returns an Axes (or a `FacetGrid`); you have full control.
- **Aggregations with `errorbar`** — seaborn auto-computes confidence intervals; understand what `errorbar=("ci", 95)` vs `"se"` vs `"sd"` means before you ship.
- **Categorical order**: `sns.boxplot(..., order=["Mon", "Tue", ...])`. Otherwise alphabetical bites you.

## Common pitfalls

1. **`plt.show()` between cells** — clears the figure; you can't `savefig` after.
2. **Saving a FacetGrid** — `g.fig.savefig(...)`, not `plt.savefig()`.
3. **Forgetting `kind=`** in `relplot`/`displot` — defaults exist but make them explicit.
4. **Heatmap without `vmin`/`vmax`** — correlations should be `vmin=-1, vmax=1, center=0`.
5. **Treating `barplot` as a count plot** — `barplot` averages numeric y. Use `countplot` for counts.

## Problem-solving framing

When you have a fresh dataframe and 30 minutes:

1. `sns.pairplot(df, hue=target_col)` — instant feel for distributions and relationships.
2. `sns.heatmap(df.corr(numeric_only=True), annot=True, cmap="RdBu_r", center=0)` — what moves together.
3. For each interesting pair, a focused `relplot` or `displot` with the target as `hue`.
4. Drop into matplotlib for the chart you ship.

## Self-tests

- Use `catplot` to draw a 2x3 grid faceting tip% by day and time.
- Use `regplot` to fit a regression line and read off the slope from the chart (not just the data).
- Make a correlation heatmap with proper diverging colormap and centered at zero.
- Convert a seaborn axes-level chart into a saved 130 dpi PNG with no top/right spines.
- Build a pair plot for the iris dataset and identify the most separable feature pair.

## Practicals

1. `01_axes_level.py` — scatter, hist, box on the tips dataset.
2. `02_figure_level.py` — facets via `relplot` / `displot` / `catplot`.
3. `03_polish.py` — seaborn for shape, matplotlib for finish.

## Resources

- Official docs: https://seaborn.pydata.org/
- Seaborn tutorial (official): https://seaborn.pydata.org/tutorial.html — short, very good.
- "Fundamentals of Data Visualization" (Claus Wilke) — pairs well with seaborn defaults.
