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

The project pins **Python 3.12** (a hard CrewAI requirement — see the
Infrastructure module in the book) and locks its dependencies in a
cross-platform `requirements.txt`.

**macOS / Linux:**

```bash
make install
source venv/bin/activate
```

`make install` creates `venv/` (if it doesn't already exist) and installs the
pinned dependencies from `requirements.txt`.

**Windows** (no `make`; the POSIX `venv/bin` paths don't apply). Use
[uv](https://docs.astral.sh/uv/) directly. First install uv itself, if you
don't already have it. The standalone installer works everywhere:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
# or, if you have the winget package manager:
winget install --id=astral-sh.uv -e
```

Then create the environment and install the dependencies. `uv` will fetch a
Python 3.12 toolchain automatically if you don't have one:

```powershell
uv venv --python 3.12 .venv
uv pip install -r requirements.txt
.venv\Scripts\Activate.ps1
```

> **Keep the checkout path short.** Windows' default 260-character path limit
> (`MAX_PATH`) trips deeply-nested dependencies: from a long, deeply-nested
> folder, imports of files under packages like `crewai` or `opentelemetry` fail
> with cryptic `ModuleNotFoundError`s *for files that exist on disk*. Clone to a
> short path (e.g. `C:\dev\glass-box-blueprint`), or enable long-path support
> (set the `LongPathsEnabled` registry value and `git config --system
> core.longpaths true`).

The lock file carries environment markers, so `uv pip install` automatically
skips the Unix-only packages (e.g. `uvloop`) that can't build on Windows and
pulls in the Windows-only ones (e.g. `pywin32`). The story behind that fix is
written up as a Field Note ("Reproducing the Setup on Windows") in the book.

On Windows, also run the scenarios with **UTF-8 mode enabled** so CrewAI's
emoji-laden console output doesn't trip the default `cp1252` codec (a
`'charmap' codec can't encode character` error). Either pass `-X utf8` per run
or set it once for the session:

```powershell
$env:PYTHONUTF8 = "1"      # for the current shell
python scenarios\01_market_analyst.py
```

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
| `03_corporate_spy.py` | Single agent auditing public vs. internal narratives; the script archives the report to `final_report.txt` | `search_internet`, `read_local_file`, `write_to_file` |
| `04_research_team.py` | Two-agent handoff: data retrieval followed by executive summary synthesis | `search_internet`, `read_local_file` |
| `05_document_summarizer.py` | Single agent summarizing a PDF passed as a CLI argument, e.g. `python scenarios/05_document_summarizer.py path/to/doc.pdf` | `read_pdf_file` |
| `06_quant_analyst.py` | Single agent solving exact math/stats problems by writing and running Python instead of guessing | `run_python_code` |
| `07_team_notifier.py` | Single agent composing a status update and posting it to Slack, e.g. `python scenarios/07_team_notifier.py "release shipped"` | `send_slack_message` |

`03_corporate_spy.py` and `04_research_team.py` read an "internal truth" file,
`company_secrets.txt`, which is gitignored (it stands in for confidential data).
A committed `company_secrets.example.txt` holds fictional sample contents, and
both scenarios copy it to `company_secrets.txt` on first run, so they work from a
fresh clone — edit `company_secrets.txt` if you want to experiment with different
"internal" data. `03_corporate_spy.py` writes its report to `final_report.txt`
(also gitignored, as generated output); the script writes that file itself rather
than relying on the model to call `write_to_file` — see the deterministic-control
note in the book.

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
with [uv](https://docs.astral.sh/uv/)'s `uv pip compile --universal`.

The `--universal` flag produces a **cross-platform** lock: every
platform-specific dependency carries an environment marker (e.g.
`uvloop==0.22.1 ; ... sys_platform != 'win32'`), so a single `requirements.txt`
installs correctly on Linux, macOS, and Windows. (The project previously used
pip-tools, whose `pip-compile` resolves only for the current platform and so
produced a macOS-only lock that failed to install on Windows.)

Don't hand-edit `requirements.txt` — it's generated and annotates every
transitive package with a `# via` comment showing what pulled it in.

To add, remove, or change a direct dependency:

1. Edit `requirements.in`.
2. Regenerate the lock file:

   ```bash
   make lock          # macOS / Linux
   ```

   The `make` targets are POSIX-only. On Windows (or anywhere without `make`),
   run the underlying command directly — it's identical to what `make lock` and
   CI run:

   ```powershell
   uv pip compile --universal --python-version 3.12 requirements.in -o requirements.txt
   ```

3. Install the updated lock file and commit both files:

   ```bash
   make install       # or, on Windows: uv pip install -r requirements.txt
   git add requirements.in requirements.txt
   git commit -m "Update dependencies"
   ```

To upgrade all pinned versions to their latest compatible releases:

```bash
make upgrade          # or: uv pip compile --universal --python-version 3.12 --upgrade requirements.in -o requirements.txt
```

The `--python-version 3.12` pin keeps the resolution deterministic and matches
the [`check-requirements`](.github/workflows/check-requirements.yml) CI job,
which recompiles the lock and fails if your committed `requirements.txt` is out
of date.

### Makefile targets

The Makefile is a convenience wrapper for macOS/Linux; each target maps to a
`uv` command you can run directly on any platform (see above).

| Target | Description |
| --- | --- |
| `make install` | Create `venv/` if needed, install pinned deps from `requirements.txt` |
| `make lock` | Regenerate `requirements.txt` from `requirements.in` (universal, Python 3.12) |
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
