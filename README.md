# agentexample

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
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
   pip install pip-tools  # one-time, if not already installed
   pip-compile requirements.in -o requirements.txt
   ```

3. Install the updated lock file and commit both files:

   ```bash
   pip install -r requirements.txt
   git add requirements.in requirements.txt
   git commit -m "Update dependencies"
   ```

To upgrade all pinned versions to their latest compatible releases:

```bash
pip-compile --upgrade requirements.in -o requirements.txt
```
