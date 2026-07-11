# agentexample

## Setup

```bash
make install
source venv/bin/activate
```

`make install` creates `venv/` (if it doesn't already exist) and installs the
pinned dependencies from `requirements.txt`.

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
