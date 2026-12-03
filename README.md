# Language models for social scientists: two live demos

Two Jupyter notebooks for an econometrics class. The models run on your own computer through [Ollama](https://ollama.com):
free, offline once downloaded, and no data leaves the machine. One optional section calls Claude Haiku through the paid API.

| Notebook | What it shows |
|---|---|
| `language_models_demo.ipynb` | The three kinds of language models: **generative** (base model → chat model → agent with tools), **embeddings**, **decision models** (zero-shot classifier) |
| `uzbekistan_coding_demo.ipynb` | The same methods on a real project: code 3,560 paragraphs of Uzbekistan's education laws, compare with the project's codes, test a hypothesis with a logit |

## Setup (once)

You need about 8 GB of free disk (models ≈ 6 GB, Python packages ≈ 1.5 GB) and 16 GB of RAM is best:
the four models together take about 7 GB of memory. Notebook 2 alone needs about 4.5 GB.

### 1. Install Ollama

Ollama downloads the models and runs them in the background.

- **macOS / Windows:** install the app from [ollama.com/download](https://ollama.com/download) (on a Mac, `brew install ollama` also works)
- **Linux:** `curl -fsSL https://ollama.com/install.sh | sh`

Check that it works: `ollama --version`

### 2. Download the models (≈ 5 GB)

```bash
ollama pull llama3.2:1b-text-q4_K_M        # 0.8 GB  base model, autocomplete only    (notebook 1)
ollama pull llama3.2:1b                    # 1.3 GB  the same model, chat-tuned        (notebook 1)
ollama pull qwen3:4b-instruct-2507-q4_K_M  # 2.5 GB  chat model that can call tools   (notebooks 1 and 2)
ollama pull qwen3-embedding:0.6b           # 0.6 GB  embedding model                  (notebooks 1 and 2)
```

Notebook 2 only needs the last two. Quick test: `ollama run llama3.2:1b "Say hi in five words"`

### 3. Get the code and the Python environment

This uses [uv](https://docs.astral.sh/uv/getting-started/installation/) (`curl -LsSf https://astral.sh/uv/install.sh | sh`).

```bash
git clone https://github.com/RakhmatovTemur/advanced-quant-llm-demo.git
cd advanced-quant-llm-demo
uv venv -p 3.12 .venv
uv pip install -p .venv/bin/python -r requirements.txt
.venv/bin/python -m ipykernel install --user --name llm-demo --display-name "LLM demo (Python 3.12)"
```

On Windows, write `.venv\Scripts\python` instead of `.venv/bin/python`.

### 4. Download the decision model (≈ 1 GB)

The zero-shot classifier (DeBERTa) comes from Hugging Face, not Ollama:

```bash
.venv/bin/python -c "from huggingface_hub import snapshot_download; snapshot_download('MoritzLaurer/deberta-v3-base-zeroshot-v2.0')"
```

## Run

```bash
OLLAMA_MAX_LOADED_MODELS=4 OLLAMA_KEEP_ALIVE=2h ollama serve   # terminal 1 (quit the Ollama app first)
.venv/bin/jupyter lab                                          # terminal 2
```

Open a notebook, choose the **LLM demo** kernel, and run the first cell. It loads every model and prints `Ready: …`.
After that the local sections need no internet.

The two settings keep all four models in memory for two hours, so nothing reloads in the middle of class.
Plain `ollama serve` (or just the running app) also works, and is the better choice with 8 GB of RAM: models then load
when needed, and the first call to each one is slower.

| Problem | Fix |
|---|---|
| `model "…" not found` | Run the `ollama pull` line for that model |
| `Failed to connect to Ollama` | Ollama is not running: start the app or `ollama serve` |
| `address already in use` from `ollama serve` | The Ollama app is still running: quit it, or skip `ollama serve` |
| The first cell fails on DeBERTa | Do setup step 4 |

## Notebook 1: three kinds of language models

- **1a Base model:** pure autocomplete, with the next-token probabilities.
- **1b Chat model:** the same model after instruction tuning.
- **1c Agent:** an LLM in a loop with one tool (run Python), estimating a regression on made-up school data.
  The cell waits for **Enter** between steps; set `pause=False` to run it straight through.
- **2 Embeddings:** parent comments as vectors, search by meaning, a 2-D map.
- **3 Decision model:** zero-shot classification, compared with asking the chat model.

`helpers.py` holds the charts and display code, so the notebook shows only the model calls.

## Notebook 2: coding Uzbekistan's education laws

The project's 3,560 coded paragraphs (45 acts, 1989–2026) are coded again for one code, **C1 Loyalty and ideology**, by a
local LLM, embeddings, a decision model and (optionally) Claude Haiku. The notebook then measures agreement with the
project's codes (Cohen's κ) and runs a logit: do acts adopted after a lethal threat to the regime stress loyalty and ideology more?

- `data/`: the corpus (English translations of the acts, from [lex.uz](https://lex.uz)), the project's codes, and the list of events.
  The translations are machine-made research aids: check the original before quoting.
- `codes/`: saved runs, so the notebook runs in under a minute instead of about 13. A cell loads its saved run if there is one;
  delete the file to run that coder live (the local LLM takes about 10 minutes for all paragraphs).
- `uzbek_helpers.py`: the paragraph splitter, saved runs, parallel calls and charts.

### Claude Haiku (optional, paid)

Section 4 is the local LLM of section 1 again, with the same question and the same YES/NO answer, but the model is
Claude Haiku on Anthropic's servers. The only differences are the API key and the bill. Skip its three code cells and
the rest of the notebook still runs.

1. Get an API key at [console.anthropic.com](https://console.anthropic.com) and put it in your shell, never in the notebook:
   ```bash
   export ANTHROPIC_API_KEY=...    # then start jupyter lab from this same terminal
   ```
2. Run the six-example cell first. It costs a fraction of a cent and checks the key.
3. The full run: about **$0.10** and a few minutes (an estimate). Results are saved to `codes/haiku.pkl`;
   if some requests fail, rerunning the cell sends only those.
