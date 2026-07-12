.PHONY: install lock upgrade

VENV := venv
PYTHON := $(VENV)/bin/python
PIP := $(VENV)/bin/pip

# Create the venv (if needed) and install pinned dependencies from requirements.txt.
install:
	test -d $(VENV) || python3 -m venv $(VENV)
	$(PIP) install -r requirements.txt

# Regenerate requirements.txt from requirements.in after editing direct deps.
# --universal emits a cross-platform lock (with environment markers) so the same
# file installs on Linux, macOS, and Windows; --python-version pins the
# resolution target to the project's Python (must match CI's lock-check).
lock:
	uv pip compile --universal --python-version 3.12 requirements.in -o requirements.txt

# Upgrade all pinned versions to their latest compatible releases.
upgrade:
	uv pip compile --universal --python-version 3.12 --upgrade requirements.in -o requirements.txt
