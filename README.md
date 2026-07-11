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
