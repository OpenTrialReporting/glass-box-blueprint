.PHONY: install lock upgrade

VENV := venv
PYTHON := $(VENV)/bin/python
PIP := $(VENV)/bin/pip

# Create the venv (if needed) and install pinned dependencies from requirements.txt.
install:
	test -d $(VENV) || python3 -m venv $(VENV)
	$(PIP) install -r requirements.txt

# Regenerate requirements.txt from requirements.in after editing direct deps.
lock:
	$(PIP) install -q pip-tools
	$(VENV)/bin/pip-compile requirements.in -o requirements.txt

# Upgrade all pinned versions to their latest compatible releases.
upgrade:
	$(PIP) install -q pip-tools
	$(VENV)/bin/pip-compile --upgrade requirements.in -o requirements.txt
