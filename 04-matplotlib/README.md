# Matplotlib — The Plotting Substrate

Matplotlib is old, ugly out of the box, and absolutely essential. Every other Python plotting library (seaborn, pandas plotting, even parts of plotly) builds on it or imitates it. You learn matplotlib because it gives you the *primitives* — once you have those, everything else is sugar.

## The two APIs (and which to use)

Matplotlib has two coexisting styles. Pick one and stay consistent.

### `pyplot` — stateful, MATLAB-like

```python
import matplotlib.pyplot as plt
plt.plot([1, 2, 3], [4, 5, 6])
plt.title("Bad for anything serious")
plt.show()
```

Quick to type, opaque about what is being drawn where. Fine for one-off REPL plots. Not what you put in code.

### Object-oriented — `Figure` and `Axes`

```python
fig, ax = plt.subplots(figsize=(8, 5))
ax.plot([1, 2, 3], [4, 5, 6])
ax.set_title("Use this style")
ax.set_xlabel("x"); ax.set_ylabel("y")
fig.tight_layout()
fig.savefig("out.png", dpi=130)
```

You explicitly create a Figure (the canvas) and one or more Axes (the actual plots). Every method you'd want is `ax.something(...)` or `fig.something(...)`. **This is the only style you should write in scripts.**

## Anatomy of a Figure

```
Figure                ← the canvas
  Axes                ← one plot panel (most figures have 1+)
    Axis (x, y)       ← the rulers
    Lines / Patches / Collections   ← the marks you draw
    Title, Legend, Spines
```

Internalize this. When something looks wrong, ask "is this an Axes property or a Figure property?" `ax.set_title`, `fig.suptitle`. `ax.set_xlabel`, `ax.set_xlim`. `fig.savefig`, `fig.tight_layout`.

## Choosing the right chart for the question

This is more important than knowing every chart type.

| Question                                 | Chart                            |
|------------------------------------------|----------------------------------|
| How much / how many?                     | bar                              |
| How has it changed over time?            | line                             |
| What is the distribution?                | histogram, KDE, box, violin      |
| How are two things related?              | scatter (+ regression line)      |
| Proportions / share?                     | stacked bar, NOT a pie           |
| Categorical comparison                   | grouped or dodged bar            |
| Geographic                               | map (geopandas / plotly)         |
| Many-to-many relationships               | heatmap, pair plot               |

Pies are almost never the right answer. Use a horizontal bar chart sorted by value.

## Subplots

```python
fig, axes = plt.subplots(2, 3, figsize=(15, 8), sharex=True, sharey=True)
for ax, name in zip(axes.flat, names):
    ax.plot(...)
    ax.set_title(name)
fig.suptitle("Six panels in one figure")
fig.tight_layout()
```

`sharex=True` / `sharey=True` removes redundant axis ticks across panels. `axes.flat` lets you iterate even when the grid is 2-D.

## Styling, without going overboard

```python
plt.style.use("seaborn-v0_8-whitegrid")   # or "ggplot", "fivethirtyeight"

ax.spines[["top", "right"]].set_visible(False)   # remove chart junk
ax.tick_params(axis="both", labelsize=10)
ax.grid(axis="y", alpha=0.3)
```

A clean chart is a chart with: clear axis labels, a title that names the unit, no redundant ink, and 1-3 colors max. Don't reach for rainbow palettes.

## Colormaps

- **Sequential** (`viridis`, `plasma`, `magma`): for one-direction quantitative data. Default for heatmaps.
- **Diverging** (`RdBu`, `coolwarm`): for data with a meaningful midpoint (correlations, returns).
- **Qualitative** (`tab10`, `Set2`): for categorical data with no order.

`jet` and `rainbow` are colorblind-hostile and perceptually nonuniform. Avoid them.

## Saving figures

```python
fig.savefig("out.png", dpi=150, bbox_inches="tight")
fig.savefig("out.pdf")                  # vector — infinite zoom
fig.savefig("out.svg")
```

- `dpi=150` is a good default for raster.
- `bbox_inches="tight"` crops whitespace.
- Use PDF/SVG for slides and papers; PNG for the web.

## The narrative layer

The chart is a sentence, not a paragraph. Each chart should answer **one** question and you should be able to write the answer in the title:

- Bad: "Sales over time"
- Better: "Q4 2024 sales (USD) by region"
- Best: "EU sales grew 18% in Q4 2024, driven by Germany"

The last form is hard at first but it's what executives respond to.

## Common pitfalls

1. **`plt.plot` everywhere** — works in a notebook, breaks the moment you have two figures.
2. **No `tight_layout`** — labels get clipped on save.
3. **Default dpi** — too low for slide decks; saves blurry.
4. **Sharing axes you shouldn't** — comparing two unrelated metrics on a shared y-axis is misleading.
5. **Forgetting `plt.close(fig)`** in loops — your script eats RAM and Jupyter kernels die.
6. **Pie chart with 7+ slices** — use a bar.

## Problem-solving framing for charting

1. **Write the question first.** "Did churn drop after we shipped onboarding v2?"
2. **Choose the unit** (cohort, customer, day) and the metric (churn rate).
3. **Pick the chart family** before opening matplotlib (use the table above).
4. **Sketch it on paper.** 60 seconds saves you 20 minutes of plt incantations.
5. **Make it ugly first**, then style. Get the data right before the colors.
6. **Title is the answer.** Re-read it. Does it state the finding?

## Self-tests

- Make a 2x2 grid of subplots, each with its own title, sharing the x-axis.
- Save the same figure as PNG at 150 dpi and as PDF without re-drawing.
- Add a horizontal reference line at y=mean and annotate it.
- Style a chart with no top/right spines, only horizontal gridlines, and two-color categorical encoding.
- Show on the same plot a histogram and a vertical line marking the median.

## Practicals

1. `01_anatomy.py` — Figure, Axes, OO style, subplots.
2. `02_chart_zoo.py` — line, bar, scatter, histogram, box, heatmap. The right chart per question.
3. `03_storytelling.py` — bad chart vs good chart, side by side, with annotations.

## Resources

- Official docs: https://matplotlib.org/stable/
- Cheatsheets PDF (official): https://matplotlib.org/cheatsheets/
- "Storytelling with Data" (Cole Knaflic) — non-technical but it will permanently improve every chart you make.
- "Fundamentals of Data Visualization" (Claus Wilke, free online) — the chart-choice book.
