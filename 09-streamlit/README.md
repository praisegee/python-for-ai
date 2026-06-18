# Streamlit — Demos That Convince Stakeholders

Streamlit is how a data person ships an interactive UI without learning React. The right tool for: internal dashboards, model demos, data labeling tools, exec-facing one-page apps. The wrong tool for: customer-facing production apps, anything that needs deep custom interactions, or low-latency UX.

## The mental model — "the script reruns"

This is the one thing you must understand:

> Streamlit reruns your entire script from top to bottom every time the user touches a widget.

That's the model. Click a button — script reruns. Change a slider — script reruns. Type in a chat input — script reruns. The Python code is the source of truth; widgets just provide values you read on each rerun.

This is the opposite of React (where you carefully manage state and only re-render parts of the tree). It feels weird at first, then liberating: you write Python in a straight line.

```python
import streamlit as st

st.title("Hello")
name = st.text_input("Your name", value="Ada")
if st.button("Greet"):
    st.write(f"Hi, {name}!")
```

Each interaction triggers a fresh execution. Everything outside `if st.button(...)` runs on every rerun.

## The two consequences of "script reruns"

### 1. You need `st.session_state` for things that must persist

Anything you want to survive across reruns goes in `session_state`:

```python
if "count" not in st.session_state:
    st.session_state.count = 0
if st.button("Increment"):
    st.session_state.count += 1
st.write(f"Count: {st.session_state.count}")
```

This is your client-side state store. Treat it like a dict.

### 2. You need caching, because reruns can be expensive

Two decorators:

```python
@st.cache_data           # for serializable data: DataFrames, arrays, lists, dicts
def load_data(path: str) -> pd.DataFrame:
    return pd.read_csv(path)

@st.cache_resource       # for non-serializable resources: ML models, DB clients
def load_model():
    return joblib.load("model.joblib")
```

- `cache_data` keys on the function args and returns a fresh copy each call (so mutating one doesn't affect the cache).
- `cache_resource` returns the same instance every time. Perfect for ML models, where reloading costs seconds.

Use both aggressively. Without them, Streamlit apps feel slow.

## Component categories

### Layout

- `st.sidebar` — left panel; put filters here.
- `st.columns(n)` — split horizontally.
- `st.tabs(["A", "B"])` — tabbed content.
- `st.container()` — a logical block (useful with `with`).
- `st.expander("Details")` — collapsible section.

```python
left, right = st.columns([2, 1])     # ratio 2:1
with left:
    st.line_chart(df)
with right:
    st.metric("Revenue", "$120K", delta="+8%")
```

### Inputs

`button`, `text_input`, `text_area`, `number_input`, `slider`, `selectbox`, `multiselect`, `radio`, `checkbox`, `date_input`, `time_input`, `file_uploader`, `color_picker`, `camera_input`, `chat_input`.

Each takes an optional `key=` — give it a unique key when you have multiple instances or when you want to read/write it via `session_state`.

### Display

- `st.write` — magic: dataframes, strings, charts, dicts, Markdown.
- `st.markdown` — explicit Markdown with HTML allowed.
- `st.dataframe` — interactive, sortable, scrollable table.
- `st.metric` — big number with delta indicator.
- `st.plotly_chart`, `st.altair_chart`, `st.pyplot` — pass a chart object.
- `st.image`, `st.audio`, `st.video`.
- `st.json` — collapsible JSON tree.

### Forms — batched submission

By default, every widget triggers a rerun. A `st.form` batches them:

```python
with st.form("login"):
    user = st.text_input("user")
    pw = st.text_input("password", type="password")
    submitted = st.form_submit_button("Sign in")
if submitted:
    ...
```

Inside the form, no widget triggers a rerun until submission. Great for filter panels with many controls.

### Chat

```python
prompt = st.chat_input("Ask me something")
if prompt:
    with st.chat_message("user"):
        st.write(prompt)
    with st.chat_message("assistant"):
        st.write(generate_response(prompt))
```

`chat_input` and `chat_message` are first-class. For LLM streaming, return an iterator from `st.write_stream(...)`.

## Multi-page apps

Drop scripts into a `pages/` folder next to your main script:

```
app/
  Home.py              ← the entrypoint, you run this
  pages/
    1_Dashboard.py
    2_Predictions.py
    3_Settings.py
```

Streamlit builds the sidebar nav automatically. The number prefix controls order. Use the new `st.Page` / `st.navigation` API for more control.

## Connections (databases, files)

```python
conn = st.connection("my_db")
df = conn.query("SELECT * FROM users LIMIT 100")
```

Streamlit's `st.connection` abstracts SQL, Snowflake, GCS, etc., with config in `.streamlit/secrets.toml`. Avoid putting credentials in code.

## Deployment

- **Streamlit Community Cloud** — free, point at a GitHub repo. Best for portfolios.
- **Self-hosted** — `streamlit run app.py` behind nginx, on a small VM. Simple.
- **Containerized** — bundle in Docker; deploy to any cloud (Cloud Run, App Service, etc.).

Streamlit is one process per user *session* (multiple sessions share the same process). For high-traffic apps, you scale by running multiple instances behind a load balancer with session affinity.

## Best practices

- **Move heavy work behind `@st.cache_data` / `@st.cache_resource`.** Always.
- **Use `st.session_state` for everything that must persist.** Don't put state in globals.
- **Build a sidebar with filters; main area shows the answer.** This pattern works for 90% of dashboards.
- **One screen, one question.** Don't pack five charts to "let users explore" — pick the chart that answers the brief.
- **Show "stale" indicators** when data is from a cache. Build trust.
- **Use `st.spinner("Loading...")` and `st.progress` for slow steps.** Perception of speed > speed.
- **Hide debugging UI** behind an `st.checkbox("Show advanced")` so the default view is clean.

## Common pitfalls

1. **Forgetting reruns** and being surprised work happens "too often" — cache it.
2. **Mutating cached objects** — make copies if you'll mutate.
3. **Using `time.sleep` to "wait"** — block the rerun, the UI freezes.
4. **Streamlit is single-threaded per session.** Long-running ML inside a request blocks that user. Use background tasks or a separate service (FastAPI!) for heavy work.
5. **Custom JavaScript / fine-grained UX** — past a point you want a real frontend; Streamlit is not it.

## Streamlit vs Gradio vs Dash

- **Streamlit** — fastest to build, opinionated layout, "script reruns" model.
- **Gradio** — best for ML demos, prebuilt input/output components for text/image/audio, Hugging Face integration.
- **Dash** — Flask-based, React under the hood, more control, more code.
- **Panel** — flexible but heavier.

If your demo is "load a model and click a button," Gradio is faster. If it's a multi-panel dashboard, Streamlit. If it's a real app, write a real frontend.

## Problem-solving framing

For any Streamlit task, ask:

1. **What is the question the user opens this app to answer?** Write it down.
2. **What controls do they need to refine the answer?** Those are the sidebar inputs.
3. **What single chart or metric *is* the answer?** That goes top-center.
4. **What's the supporting detail?** Below the fold or in tabs.
5. **Will I show this to non-technical people?** If yes, hide units, code, debug panels. Trust comes from clean UI.

## Self-tests

- Build a 2-column dashboard with a sidebar of filters and a chart that responds.
- Cache a slow data load with `@st.cache_data` and a model load with `@st.cache_resource`.
- Use `st.session_state` for a counter that survives reruns.
- Build a form with 4 inputs and a submit button that only fires on submission.
- Build a basic chat UI with `chat_input` and `chat_message`.
- Deploy your dashboard to Streamlit Community Cloud (this is the resume artifact).

## Practicals

1. `01_basics.py` — widgets and the rerun model.
2. `02_dashboard.py` — sidebar filters + cached data + charts (a real-shaped app).
3. `03_ml_demo.py` — load the Titanic model and let users predict survival.

## Resources

- Official docs: https://docs.streamlit.io — well organized, with copy-pasteable demos.
- Streamlit gallery: https://streamlit.io/gallery — see what's possible.
- `streamlit hello` — built-in demo app showing every component.
