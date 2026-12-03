"""Plumbing for the Uzbekistan coding demo: corpus splitting, caching, parallel runs, cost, charts.

Nothing in here is needed to understand the methods - it only keeps the notebook short.
Data in ./data comes from the (read-only) Uzbekistan project folder; see README.
"""
import concurrent.futures as cf, pickle, re, threading, time
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import ollama
from IPython.display import display, HTML
from sklearn.metrics import cohen_kappa_score, precision_score, recall_score
import statsmodels.formula.api as smf

from helpers import PALETTE, INK, INK2, GRID, _short  # same chart style as the first notebook

__all__ = ["split_paragraphs", "load_units", "load_events", "warm_up", "cached", "run_parallel",
           "haiku_cost", "plot_similarity", "agreement", "plot_agreement", "after_event",
           "plot_timeline", "same_test", "plot_odds"]

DATA, CACHE = Path("data"), Path("codes")
CODED_PARTS = {"preamble", "goal", "principle", "task", "target", "structure", "definition"}  # what the project coded
pd.set_option("display.max_colwidth", 110)
LINE = re.compile(r"^\[([^\]]+)\] \(([^)]*)\) (.+)$", re.M)  # "[lex.uz id] (part) text", one paragraph per line


# ---------- corpus ----------
def split_paragraphs(path):
    """Split one translated act into paragraphs: (unit_id, doc_key, part, text)."""
    path = Path(path)
    doc = path.name.removesuffix(".en.md")
    return [(f"{doc}:{i}", doc, part, text) for i, part, text in LINE.findall(path.read_text(encoding="utf-8"))]


def _meta(path):
    head = path.read_text(encoding="utf-8").split("---")[1]
    get = lambda k: re.search(rf"^{k}: \"?(.*?)\"?$", head, re.M)[1]
    return {"doc_key": path.name.removesuffix(".en.md"), "title": get("title_en"), "adopted": get("adopted")}


def load_units():
    """All acts → paragraphs → the parts the project coded, with the project's codes (C1 = loyalty & ideology)."""
    files = sorted((DATA / "corpus").glob("*.en.md"))
    d = pd.DataFrame([p for f in files for p in split_paragraphs(f)], columns=["unit_id", "doc_key", "part", "text"])
    d = d[d.part.isin(CODED_PARTS)]
    meta = pd.DataFrame([_meta(f) for f in files]).drop(columns="adopted")
    codes = pd.read_csv(DATA / "project_codes.csv", parse_dates=["adopted"])
    d = d.merge(codes, on="unit_id").merge(meta, on="doc_key").reset_index(drop=True)  # inner join: drops 104 pilot units
    d["C1"] = d.C.str.split(";").apply(lambda c: int("C1" in c))
    d["doc_id"] = pd.factorize(d.doc_key)[0]
    d["trend"] = (d.adopted - pd.Timestamp("2000-01-01")).dt.days / 365.25   # years since 2000
    return d


def load_events():
    return pd.read_csv(DATA / "threat_events.csv", parse_dates=["start_date"])


# ---------- running models ----------
def warm_up(models=("qwen3:4b-instruct-2507-q4_K_M", "qwen3-embedding:0.6b")):
    for m in models:
        (ollama.embed(m, "hello", keep_alive="2h") if "embedding" in m else ollama.generate(m, "", keep_alive="2h"))
    print("Ready:", ", ".join(models))


def cached(name, compute):
    """Run compute() once and keep the result in codes/<name>.pkl; later calls load it. Delete the file to rerun live."""
    path = CACHE / f"{name}.pkl"
    if path.exists():
        out = pickle.loads(path.read_bytes())
        print(f"{name}: loaded saved run ({out['secs'] / 60:.1f} min when it ran) · delete {path} to rerun live")
        return out["result"]
    t = time.time()
    result = compute()
    CACHE.mkdir(exist_ok=True)
    path.write_bytes(pickle.dumps({"result": result, "secs": time.time() - t}))
    print(f"{name}: {len(result)} done in {(time.time() - t) / 60:.1f} min · saved to {path}")
    return result


def run_parallel(fn, items, workers=1, name=None):
    """fn(item) for every item, `workers` at a time, with a progress line.

    With a name, results are kept in codes/<name>.pkl: a rerun loads them and only redoes items that failed.
    A failed item gives None (rerun the cell to retry just those); if nothing succeeds the run stops early and saves nothing."""
    items = list(items)
    path = CACHE / f"{name}.pkl" if name else None
    saved = pickle.loads(path.read_bytes()) if path and path.exists() else {"result": [None] * len(items), "secs": 0.0}
    out, todo = saved["result"], [i for i, o in enumerate(saved["result"]) if o is None]
    if not todo:
        print(f"{name}: loaded saved run ({saved['secs'] / 60:.1f} min when it ran) · delete {path} to rerun live")
        return out
    if len(todo) < len(items):
        print(f"{name}: {len(items) - len(todo):,} saved, running the {len(todo):,} missing")
    errors, ok, stop, lock = [], [0], threading.Event(), threading.Lock()
    def safe(i):
        if stop.is_set():
            return
        try:
            result = fn(items[i])
            with lock:
                out[i] = result; ok[0] += 1
        except Exception as e:  # noqa: BLE001 - one bad paragraph shouldn't cost the whole run
            with lock:
                errors.append(f"{type(e).__name__}: {e}"[:300])
                if len(errors) >= 20 and ok[0] == 0:
                    stop.set()  # nothing works (bad key, no network): don't send the other requests
    bar, t = display(HTML(""), display_id=True), time.time()
    try:
        with cf.ThreadPoolExecutor(workers) as ex:
            try:
                for n, _ in enumerate(ex.map(safe, todo), 1):
                    if bar and (n % 25 == 0 or n == len(todo)):
                        bar.update(HTML(f"<code>{n:,}/{len(todo):,} paragraphs · {time.time() - t:.0f}s</code>"))
            except BaseException:  # interrupted: let the requests in flight finish, skip the rest
                stop.set()
                raise
    finally:
        if path and ok[0]:
            CACHE.mkdir(exist_ok=True)
            path.write_bytes(pickle.dumps({"result": out, "secs": saved["secs"] + time.time() - t}))
    if ok[0] == 0:
        raise RuntimeError(f"every request failed, nothing saved. First error: {errors[0] if errors else '?'}")
    if failed := sum(o is None for o in out):
        print(f"{failed} paragraphs failed → None (rerun the cell to retry only those). First error: {errors[0]}")
    elif path:
        print(f"{name}: {len(items):,} done in {(time.time() - t) / 60:.1f} min · saved to {path}")
    return out


PRICE = {"input_tokens": 0.10, "cache_creation_input_tokens": 0.125, "cache_read_input_tokens": 0.01, "output_tokens": 0.50}  # Haiku 5.5, $ per million


def haiku_cost(usages):
    """Dollar cost of a list of response.usage dicts (Haiku 5.5 rates, prompts ≤100k tokens)."""
    tok = {k: sum(u.get(k) or 0 for u in usages if u) for k in PRICE}
    print("tokens:", {k.replace("_input_tokens", "").replace("_tokens", ""): f"{v:,}" for k, v in tok.items()})
    return round(sum(PRICE[k] * v for k, v in tok.items()) / 1e6, 3)


# ---------- agreement ----------
def agreement(reference, codings):
    """Cohen's kappa, precision and recall of each 0/1 coding against the reference coding."""
    rows = {}
    for name, pred in codings.items():
        ok = pd.notna(pred)
        y, p = reference[ok].astype(int), pd.Series(pred)[ok].astype(int)
        rows[name] = {"kappa": cohen_kappa_score(y, p), "precision": precision_score(y, p, zero_division=0),
                      "recall": recall_score(y, p), "flagged": int(p.sum()), "coded": int(ok.sum())}
    return pd.DataFrame(rows).T.round(2).astype({"flagged": int, "coded": int})


def plot_agreement(table, benchmark=0.96):
    t = table.sort_values("kappa")
    fig, ax = plt.subplots(figsize=(8, 0.55 * len(t) + 1.2))
    ax.barh(t.index, t.kappa, color=PALETTE[0], height=0.55)
    for i, k in enumerate(t.kappa):
        ax.text(k + 0.01, i, f"{k:.2f}", va="center", color=INK2)
    ax.axvline(benchmark, color=INK, ls="--", lw=1)
    ax.text(benchmark + 0.012, (len(t) - 1) / 2, f"project's 2nd coder κ = {benchmark}", rotation=90, va="center", color=INK, fontsize=9)
    ax.set_xlim(0, 1); ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1])
    ax.spines[["left"]].set_visible(False); ax.tick_params(axis="y", length=0)
    ax.set_title("Agreement with the project's C1 codes (Cohen's κ)")
    plt.show()


def plot_similarity(sim, reference, threshold):
    """Distribution of cosine similarity to the C1 definition, split by the project's code."""
    fig, ax = plt.subplots(figsize=(8, 3.6))
    bins = np.linspace(sim.min(), sim.max(), 50)
    for flag, color, label in [(0, PALETTE[0], "not C1 in project"), (1, PALETTE[1], "C1 in project")]:
        ax.hist(sim[reference == flag], bins=bins, density=True, color=color, alpha=0.75, label=label, edgecolor="white", linewidth=0.5)
    ax.axvline(threshold, color=INK, ls="--", lw=1)
    ax.text(threshold, ax.get_ylim()[1] * 0.95, f"  cut-off {threshold}", color=INK, va="top", fontsize=9)
    ax.set_yticks([]); ax.spines[["left"]].set_visible(False)
    ax.set_xlabel("cosine similarity to the codebook's C1 definition")
    ax.legend(loc="upper left", bbox_to_anchor=(0, 1.02), ncol=2)
    ax.set_title("One number per paragraph separates the codes", pad=22)
    plt.show()


# ---------- hypothesis ----------
def after_event(dates, events, months=24):
    """1 if the act was adopted within `months` after any event."""
    ev = pd.to_datetime(pd.Series(events))
    return dates.apply(lambda t: int(((t >= ev) & (t < ev + pd.DateOffset(months=months))).any()))


def plot_timeline(d, events, months=24):
    acts = d.groupby("doc_key").agg(adopted=("adopted", "first"), share=("C1", "mean"), n=("C1", "size"), post=("post", "first"))
    fig, ax = plt.subplots(figsize=(10, 4.2))
    for _, e in events.iterrows():
        ax.axvspan(e.start_date, e.start_date + pd.DateOffset(months=months), color=PALETTE[1], alpha=0.08, lw=0)
        ax.axvline(e.start_date, color=PALETTE[1], lw=1)
    for post, color, label in [(0, PALETTE[0], "other acts"), (1, PALETTE[1], f"adopted ≤{months} months after an event")]:
        a = acts[acts.post == post]
        ax.scatter(a.adopted, 100 * a.share, s=8 + a.n / 2, color=color, edgecolor="white", linewidth=1.5, label=label, zorder=3)
    ax.set_ylim(-3, 100 * acts.share.max() + 14)
    for _, e in events[events.label.notna()].iterrows():
        ax.text(e.start_date, ax.get_ylim()[1], f"{e.label} {e.start_date.year} ", rotation=90, va="top", ha="right", fontsize=8, color=INK2)
    ax.set_ylabel("% of paragraphs coded C1")
    ax.legend(loc="upper left", bbox_to_anchor=(0, -0.08), ncol=2)
    ax.set_title("45 education acts, 9 lethal events (dot size = paragraphs)")
    plt.show()


def same_test(d, codings, formula="y ~ post + trend"):
    """The same logit (SEs clustered by act) with each coding as the outcome."""
    rows = {}
    for name, y in codings.items():
        dd = d.assign(y=pd.Series(y, index=d.index).astype(float)).dropna(subset=["y"])
        m = smf.logit(formula, dd).fit(disp=0, cov_type="cluster", cov_kwds={"groups": dd.doc_id})
        lo, hi = np.exp(m.conf_int().loc["post"])
        rows[name] = {"odds ratio": np.exp(m.params["post"]), "95% CI low": lo, "95% CI high": hi, "p": m.pvalues["post"]}
    return pd.DataFrame(rows).T.round(3)


def plot_odds(table):
    t = table[::-1]
    fig, ax = plt.subplots(figsize=(8, 0.6 * len(t) + 1.2))
    y = np.arange(len(t))
    colors = [INK if name == "Project codes" else PALETTE[0] for name in t.index]
    ax.hlines(y, t["95% CI low"], t["95% CI high"], color=colors, lw=2)
    ax.scatter(t["odds ratio"], y, s=70, color=colors, edgecolor="white", linewidth=2, zorder=3)
    for i, (o, p) in enumerate(zip(t["odds ratio"], t["p"])):
        ax.text(t["95% CI high"].iloc[i] * 1.08, i, f"OR {o:.2f}, p = {p:.3f}", va="center", color=INK2, fontsize=9)
    ax.axvline(1, color=INK, ls="--", lw=1)
    ax.set_xscale("log"); ax.set_yticks(y, t.index)
    ticks = [0.5, 1, 2, 4, 8]
    ax.set_xticks(ticks, [f"{x:g}" for x in ticks]); ax.minorticks_off()
    ax.spines[["left"]].set_visible(False); ax.tick_params(axis="y", length=0)
    ax.set_xlabel("odds ratio for 'adopted after an event' (log scale)")
    ax.set_title("Same data, same model: does the coder change the answer?")
    plt.show()
