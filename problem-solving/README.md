# Problem Solving and Communication

The frameworks teach you tools. This module teaches you what to *do* with them, and how to talk about what you did. Most candidates fail interviews not because they don't know pandas, but because they can't break a fuzzy problem into pieces and can't explain a decision out loud.

## Part 1 — Thinking

### Polya's four steps (still the best general framework)

1. **Understand the problem.** Restate it in your own words. Identify the unknown, the data, the constraint.
2. **Make a plan.** What strategy? Have you seen something similar? Can you simplify?
3. **Carry out the plan.** Execute, watching for moments your plan breaks.
4. **Look back.** Sanity-check. Does the answer have the right shape? Right order of magnitude? Could you have gotten it faster?

Beginners skip step 1 and rush step 4. Make a habit of writing one sentence for each step before you write code. It looks slow; it is much faster.

### Decomposition

Big problem → sub-problems → atoms you already know how to solve. When you can't decompose, you don't understand the problem yet.

A useful question: "If I had a helper, what one task would I hand to them?" Whatever it is, that's your next sub-problem.

### First principles

Strip an idea back to definitions and constraints, not analogies. Why does the L2 norm appear in regression? Because of independent Gaussian noise. Why is cross-entropy the right loss for classification? Maximum likelihood under a categorical distribution.

You don't need to derive things constantly. You need to know that the derivation exists, so you can ask "is this assumption holding for *my* problem?" That question alone catches half of all ML bugs.

### Work backwards from a known

When stuck, find the closest problem you *can* solve and modify it. "I don't know how to do customer-level rolling features." But you know how to do a 7-day rolling mean. Make it per-customer: `groupby('customer_id').rolling('7D')`. Done.

### Reduce the problem until it's trivial

Trying to scale to 100M rows? First make it work on 1000. Then 100K. Then optimize.

Trying to fit a 100M-parameter model? First fit a 1000-parameter MLP on the same data. If that doesn't move, your pipeline is broken, not your model.

### Make it work, make it right, make it fast — in that order

Default human instinct: write fast, beautiful code first. Wrong. Write the dumbest version that produces output. *Then* refactor. *Then* optimize the bottleneck (and measure first — your guesses about bottlenecks are wrong).

## Part 2 — Debugging like a professional

1. **Read the error message.** All of it. Including the parts that scroll past.
2. **Reproduce it on a small input.** "It works on tiny data, breaks on real data" is a category of bug, not a mystery.
3. **Bisect.** Comment out half. Does it still break? Yes → bug is in the remaining half. No → it's in the other half. You converge in `log2(N)` steps.
4. **Print the *shape* of things, not just the values.** `df.shape`, `arr.dtype`, `len(x)` — half of all numeric bugs are shape mismatches.
5. **Trust the data, not your memory of it.** Re-`.head()` after every transform when you're confused.
6. **Use a debugger.** `breakpoint()` is built in. Step through. You will see things `print` can't.
7. **Rubber-duck.** Explain the bug, line by line, to a thing that can't help you. Half the time you find it before you finish.

## Part 3 — How to learn a new library

Whenever you pick up something new (Polars, JAX, Hugging Face Transformers):

1. **Read the "overview" or "1-minute tour" page in the docs.** That's it for now.
2. **Build the smallest possible toy.** Load a tiny dataset, do the simplest task, get one output.
3. **Read the *concepts* section** — DataFrame in Polars, Module in JAX, Pipeline in Transformers.
4. **Now read the API reference**, but only the parts you need for your current problem.
5. **Try to replicate something you already know how to do** in the new library. The differences teach you the design.

This sequence beats "read the whole book before coding" by a wide margin.

## Part 4 — Communication

### The pyramid principle (Barbara Minto)

State the conclusion first. Then the supporting reasons. Then the evidence.

- Bad: "We looked at three months of usage, segmented by tier, ran a regression on engagement, found that DAU dropped after onboarding v2, so we recommend reverting."
- Good: "We should revert onboarding v2. It cut DAU by 11% for free users without lifting paid conversion. Details below."

Every email, slide, README, and PR description should pass this test: would the recipient stop reading after the first sentence and act correctly?

### The data analyst's deliverable, in three layers

1. **The headline** — one sentence with a number. "Weekly active users dropped 8% after the migration."
2. **The chart** — one panel that makes the headline visible.
3. **The caveat** — one paragraph: what could explain this besides the obvious story?

Most analysts skip the third layer. Senior analysts lead with it.

### Presenting a model

When you present a model to a non-technical stakeholder:

- **Outcome before method.** "We can identify 60% of likely churners with 70% precision" before "I used gradient boosting."
- **Cost in their unit.** "Each $20 retention offer pays for itself if we save 1 in 7 contacted customers."
- **Failure modes.** Where does the model break? Be specific. They will trust you more.
- **The chart they remember.** Pick *one*. A confusion matrix in business units, a calibration plot, or a "score-vs-action" decision table.

### Interview communication: the STAR pattern

For behavioural questions: **Situation, Task, Action, Result.**

```
S: Our pipeline was breaking every Monday morning.
T: I owned the alerting on it; my job was to stop the 7am pages.
A: I bisected the failures over a month, found weekend backfills crossed the
   midnight boundary, switched the partition key from local date to UTC.
R: Zero Monday pages for the next quarter; we documented the convention.
```

Specific numbers, specific actions, in past tense. Avoid "we" when you mean "I".

### Writing a great README

The README is your only marketing.

- **One-sentence pitch at the top.** What is this and why does it exist.
- **A picture.** A screenshot or a chart. Repos with images get clicked more.
- **Quickstart.** Three commands to a working state. Not three pages of options.
- **Then everything else.**

You do not need badges. You do need a working `quickstart`.

## Part 5 — Habits that compound

- **Keep a "lessons" file.** When you learn something the hard way, write one sentence about it. Re-read monthly. This is your real curriculum after the first year.
- **One project per month, finished.** Not started. Finished beats brilliant.
- **One blog post (or LinkedIn note) per finished thing.** Even 300 words. Writing is how you discover what you don't understand.
- **Read code more than you write.** Pick a well-loved library; read 100 lines a week. You absorb idioms you would never invent.
- **Pair-program with someone better than you.** One hour beats ten of solo struggle.

## Self-tests

You should be able to, on demand:

- Take a fuzzy question ("is our retention getting worse?"), produce three precise versions of it, and pick one.
- Explain, in 60 seconds, what your last project actually did, in terms the listener cares about.
- Walk into a debugging session, write down 3 hypotheses, and bisect to one.
- Read a long error trace and point to the first line that matters.
- Look at a chart and say what's misleading about it in one sentence.
- Take a method you don't know in a library (e.g., `df.eval(...)`) and figure out what it does in under 2 minutes using the docs.
