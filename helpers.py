"""Plumbing for the language-models demo: charts, step display, fake data.

Nothing in here is needed to understand the concepts - it only keeps the notebook short.
"""
import ast, contextlib, html, io, json, os, random, warnings

os.environ.setdefault("HF_HUB_OFFLINE", "1")                 # never touch the network during class (see README)
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")   # keep the slides free of download/progress noise
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
warnings.filterwarnings("ignore", message="IProgress not found")

import matplotlib.pyplot as plt
import numpy as np
import ollama
from IPython import get_ipython
from IPython.display import HTML, Markdown, display

__all__ = ["warm_up", "show", "plot_next_tokens", "run_cell", "show_step", "show_answer",
           "make_schools_csv", "plot_map", "plot_labels"]

MODELS = ["llama3.2:1b-text-q4_K_M", "llama3.2:1b", "qwen3:4b-instruct-2507-q4_K_M", "qwen3-embedding:0.6b"]
CLASSIFIER = "MoritzLaurer/deberta-v3-base-zeroshot-v2.0"

# Validated default categorical palette (fixed order). Scatter uses only the first 3 (CVD-safe all-pairs).
PALETTE = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
SERIES = PALETTE[:3]
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({
    "figure.dpi": 110, "font.size": 11, "axes.edgecolor": GRID, "axes.labelcolor": INK2,
    "axes.spines.top": False, "axes.spines.right": False, "xtick.color": INK2, "ytick.color": INK2,
    "axes.titlesize": 13, "axes.titleweight": "bold", "axes.titlecolor": INK, "axes.titlelocation": "left",
    "legend.frameon": False, "text.color": INK,
})
if get_ipython():
    get_ipython().run_line_magic("config", "InlineBackend.figure_format = 'retina'")


def _short(text, n):
    return text if len(text) <= n else text[: n - 1] + "…"


# ---------- setup ----------
def warm_up():
    """Load every model once, so nothing stalls during the talk."""
    for m in MODELS:
        if "embedding" in m:
            ollama.embed(m, "hello", keep_alive="2h")
        else:
            ollama.generate(m, "", keep_alive="2h")  # empty prompt = just load the model
    import transformers  # first torch import is slow
    transformers.utils.logging.disable_progress_bar()
    from huggingface_hub import snapshot_download
    snapshot_download(CLASSIFIER)  # offline: fails fast if the README's one-time download wasn't done
    print("Ready:", ", ".join(MODELS + [CLASSIFIER.split("/")[1]]))


# ---------- 1a / 1b ----------
def show(prompt, completion, chat=False):
    """Prompt in bold, model output in blue - the boundary between the two is the point."""
    sep = "<br>" if chat else ""
    display(HTML(f'<div style="white-space:pre-wrap;font-family:monospace;margin:0 0 1em">'
                 f'<b>{html.escape(prompt)}</b>{sep}<span style="color:{SERIES[0]}">{html.escape(completion)}</span></div>'))


def plot_next_tokens(response):
    """Bar chart of the top next-token probabilities in an ollama.generate(..., logprobs=True) response."""
    top = response.logprobs[0].top_logprobs
    tokens = [repr(t.token) for t in top][::-1]
    probs = [float(np.exp(t.logprob)) for t in top][::-1]
    fig, ax = plt.subplots(figsize=(7, 0.42 * len(top) + 0.8))
    ax.barh(tokens, probs, color=SERIES[0], height=0.6)
    for y, p in enumerate(probs):
        ax.text(p + 0.01, y, f"{p:.2f}", va="center", color=INK2)
    ax.set_xlim(0, 1)
    ax.set_xticks([])
    ax.spines[["bottom", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0, labelsize=12)
    ax.set_title("What the model outputs: P(next token), top 8")
    plt.show()


# ---------- 1c: the agent's tool ----------
def run_cell(code):
    """Run code like a notebook cell, in THIS notebook's namespace.
    Returns printed output plus the value of the last line (errors come back as text)."""
    ns = get_ipython().user_ns if get_ipython() else globals()
    buf = io.StringIO()
    try:
        tree = ast.parse(code)
        last = ast.Expression(tree.body.pop().value) if tree.body and isinstance(tree.body[-1], ast.Expr) else None
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            exec(compile(tree, "<agent>", "exec"), ns)
            value = eval(compile(last, "<agent>", "eval"), ns) if last else None
        if value is not None:
            buf.write(str(value))
    except Exception as e:
        buf.write(f"Error: {type(e).__name__}: {e}")
    return buf.getvalue()[:3000] or "(no output)"


def show_step(step, call, result):
    raw = json.dumps({"name": call.function.name, "arguments": call.function.arguments})
    code = call.function.arguments.get("code", "")
    lines = result.splitlines()
    result = "\n".join(lines[:14] + (["…"] if len(lines) > 14 else []))
    display(Markdown(f"**Step {step} · the LLM replied with a tool call** `{_short(raw, 90)}`\n"
                     f"```python\n{code}\n```\n**Tool result → appended to the conversation**\n```text\n{result}\n```\n---"))


def show_answer(step, text):
    display(Markdown(f"**Step {step} · the LLM replied with text, no tool call → loop ends**\n\n> "
                     + text.replace("\n", "\n> ")))


def make_schools_csv(path="schools.csv", n=300, seed=7):
    """Fake school data. True model: test_score = 85 - 0.8*class_size + 0.001*spending - 0.25*pct_low_income + noise."""
    rng = random.Random(seed)
    rows = ["school_id,class_size,spending_per_pupil,pct_low_income,test_score"]
    for i in range(n):
        cs, sp, li = rng.randint(15, 35), rng.randint(8000, 16000), rng.randint(5, 90)
        y = 85 - 0.8 * cs + 0.001 * sp - 0.25 * li + rng.gauss(0, 4)
        rows.append(f"{i},{cs},{sp},{li},{y:.1f}")
    open(path, "w").write("\n".join(rows))


# ---------- 2: embeddings ----------
def plot_map(E, texts, topics, query=None):
    """2-D PCA map of embedding vectors, coloured by topic, each point labelled with its text."""
    mean = E.mean(0)
    _, _, Vt = np.linalg.svd(E - mean, full_matrices=False)
    P = (E - mean) @ Vt[:2].T
    fig, ax = plt.subplots(figsize=(9, 5.5))
    for color, topic in zip(SERIES, dict.fromkeys(topics)):
        idx = [i for i, t in enumerate(topics) if t == topic]
        ax.scatter(P[idx, 0], P[idx, 1], s=110, color=color, edgecolor="white", linewidth=2, label=topic, zorder=3)
    placed, xr, yr = [], np.ptp(P[:, 0]), np.ptp(P[:, 1])
    for (x, y), t in zip(P, texts):   # label on the left instead of the right when a neighbour is too close
        crowded = any(abs(x - px) < 0.3 * xr and abs(y - py) < 0.08 * yr for px, py in placed)
        ax.annotate(_short(t, 34), (x, y), xytext=(-8 if crowded else 8, 5), textcoords="offset points",
                    ha="right" if crowded else "left", fontsize=9, color=INK2)
        placed.append((x, y))
    if query is not None:
        vec, text = query
        qx, qy = (np.asarray(vec) - mean) @ Vt[:2].T
        ax.scatter(qx, qy, s=260, marker="*", color=INK, zorder=4, label="search query")
        ax.annotate(f'"{_short(text, 40)}"', (qx, qy), xytext=(14, 0), textcoords="offset points",
                    fontsize=10, color=INK, weight="bold", va="center")
    ax.set_xticks([]); ax.set_yticks([])
    ax.spines[["bottom", "left"]].set_visible(False)
    ax.margins(x=0.35, y=0.15)
    ax.legend(loc="upper left", bbox_to_anchor=(0, 1.0), ncol=4)
    ax.set_title("Meaning as location: 1024 numbers per comment, squashed to 2 (PCA)", pad=28)
    plt.show()


# ---------- 3: decision model ----------
def plot_labels(results, labels):
    """100% stacked bar per text: the classifier's probability for each allowed label."""
    texts = [_short(r["sequence"], 44) for r in results][::-1]
    M = np.array([[dict(zip(r["labels"], r["scores"]))[l] for l in labels] for r in results])[::-1]
    fig, ax = plt.subplots(figsize=(9, 0.45 * len(texts) + 1.2))
    left = np.zeros(len(texts))
    for j, (label, color) in enumerate(zip(labels, PALETTE)):
        ax.barh(texts, M[:, j], left=left, color=color, edgecolor="white", linewidth=2, height=0.7, label=label)
        for i, p in enumerate(M[:, j]):
            if p >= 0.25:
                ax.text(left[i] + p / 2, i, f"{p:.2f}", ha="center", va="center", color="white", fontsize=9, weight="bold")
        left += M[:, j]
    ax.set_xlim(0, 1); ax.set_xticks([])
    ax.spines[["bottom", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=len(labels))
    ax.set_title("P(label | comment): only the outcomes we allowed", pad=26)
    plt.show()
