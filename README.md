# The Glass Box Blueprint

> 🚧 **Work in progress.** This is a living learning project, actively evolving —
> code, docs, and conclusions may change as it grows. See the roadmap in the book
> (`docs/`) for what's done and what's pending.

A local, CrewAI-based agent playground: single- and multi-agent scenarios
run against a local Ollama model (Llama 3.1), backed by a shared toolbox
(`tools.py`) of web search, local file read/write, PDF parsing, Python code
execution, and Slack messaging tools.
The full narrative — learning modules, field-note experiments, troubleshooting
history, and the design principles discovered along the way — is written up as a
Quarto book, *The Glass Box Blueprint*, in [`docs/`](docs/). Render it locally
with `cd docs && quarto preview` (requires the [Quarto CLI](https://quarto.org)).

## Setup

```bash
make install
source venv/bin/activate
```

`make install` creates `venv/` (if it doesn't already exist) and installs the
pinned dependencies from `requirements.txt`.

You'll also need a local [Ollama](https://ollama.ai) server running with the
`llama3.1` model pulled (`ollama pull llama3.1`). See "Ollama models" below
for an additional one-time setup step needed for the document summarizer.

## Scenarios

Each script in `scenarios/` is a standalone CrewAI crew. Run any of them with:

```bash
python scenarios/<script>.py
```

| Script | Description | Tools used |
| --- | --- | --- |
| `01_market_analyst.py` | Single agent summarizing recent AI agent breakthroughs | `search_internet` |
| `02_tech_skeptic.py` | Single agent critically evaluating the same breakthroughs for hype vs. substance | `search_internet` |
| `03_corporate_spy.py` | Single agent auditing public vs. internal narratives, archiving findings to a file | `search_internet`, `read_local_file`, `write_to_file` |
| `04_research_team.py` | Two-agent handoff: data retrieval followed by executive summary synthesis | `search_internet`, `read_local_file` |
| `05_document_summarizer.py` | Single agent summarizing a PDF passed as a CLI argument, e.g. `python scenarios/05_document_summarizer.py path/to/doc.pdf` | `read_pdf_file` |
| `06_quant_analyst.py` | Single agent solving exact math/stats problems by writing and running Python instead of guessing | `run_python_code` |
| `07_team_notifier.py` | Single agent composing a status update and posting it to Slack, e.g. `python scenarios/07_team_notifier.py "release shipped"` | `send_slack_message` |

No sample PDF is included in the repo (`*.pdf` is gitignored, to avoid
committing third-party copyrighted documents and repo bloat). To try
`05_document_summarizer.py`, supply any PDF of your own, e.g. a paper
downloaded from [arXiv](https://arxiv.org).

`07_team_notifier.py` sends to a real Slack channel. Create an
[incoming webhook](https://api.slack.com/messaging/webhooks) and export it before
running (with it unset, the tool returns setup instructions instead of sending):

```bash
export SLACK_WEBHOOK_URL='https://hooks.slack.com/services/...'
```

## Managing dependencies

Direct dependencies are listed, unpinned, in `requirements.in`. The pinned,
fully-resolved lock file used for installs is `requirements.txt`, generated
with [pip-tools](https://github.com/jazzband/pip-tools)'s `pip-compile`.

Don't hand-edit `requirements.txt` — it's generated and annotates every
transitive package with a `# via` comment showing what pulled it in.

To add, remove, or change a direct dependency:

1. Edit `requirements.in`.
2. Regenerate the lock file:

   ```bash
   make lock
   ```

3. Install the updated lock file and commit both files:

   ```bash
   make install
   git add requirements.in requirements.txt
   git commit -m "Update dependencies"
   ```

To upgrade all pinned versions to their latest compatible releases:

```bash
make upgrade
```

### Makefile targets

| Target | Description |
| --- | --- |
| `make install` | Create `venv/` if needed, install pinned deps from `requirements.txt` |
| `make lock` | Regenerate `requirements.txt` from `requirements.in` |
| `make upgrade` | Regenerate `requirements.txt` with the latest compatible versions |

## Ollama models

Scenarios call a local Ollama server (`llm="ollama/<model>"`). Some scenarios
(e.g. `scenarios/05_document_summarizer.py`) need a larger context window
than Ollama's ~2048-token default, since a single PDF can extract to 10k+
tokens of text.

Ollama's OpenAI-compatible endpoint (`/v1/chat/completions`), which CrewAI
uses, does not honor per-request `num_ctx` overrides — the only reliable fix
is to bake `num_ctx` into a custom model via a Modelfile:

```bash
ollama create llama3.1-ctx16k -f Modelfile.llama3.1-ctx16k
```

Run this once before using scenarios that reference `ollama/llama3.1-ctx16k`.
