# ML — the non-LLM baseline

**Plain words:** learn a pattern from labelled examples (features → number) with a
classical pipeline, and measure it honestly on data it never saw.

**Behind the scenes:** `fit` stores scaler means + coefficients; `predict` applies both.
Leakage = test rows influencing training prep (shown live, with the changed numbers).

**When NOT to use classical ML:** messy text/image tasks, tiny datasets, or when an
LLM call already solves it well enough. This folder is the baseline every other
folder's LLM approach should be compared against.

## Files

| File | What |
|---|---|
| `ml_pipeline.py` | Seeded synthetic data → honest pipeline → metrics; leakage and overfit demos, all printed |
| `01_ml.ipynb` | Notebook: L0 numpy gradient descent by hand → L1 sklearn → L2 leakage → L4 cross-validation |

Run: `.venv/bin/python ML/ml_pipeline.py`
