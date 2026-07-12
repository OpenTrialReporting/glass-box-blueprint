import os
import subprocess
import sys

import requests
from crewai.tools import tool
# Importing this emits a RuntimeWarning that `duckduckgo_search` has been renamed
# to `ddgs`. That warning is left in place on purpose — it's informative, not a
# bug: it tells us the upstream package is being renamed and that a migration to
# `ddgs` is the eventual path. We keep `duckduckgo_search` for now because the
# pinned `requirements.txt` resolves to it and the `DDGS` API below is unchanged;
# the warning is the reminder to revisit that when we next touch dependencies.
from duckduckgo_search import DDGS
from pypdf import PdfReader

@tool("search_internet")
def search_internet(query: str):
    """Search the internet for the latest public information."""
    print(f"--- [ACTION] Searching Web for: {query} ---")
    try:
        # This is the "Fix": using DDGS() directly instead of the LangChain wrapper
        with DDGS() as ddgs:
            results = [r['body'] for r in ddgs.text(query, max_results=3)]
            return "\n\n".join(results)
    except Exception as e:
        return f"Error: {e}"

@tool("read_local_file")
def read_local_file(filename: str):
    """Read the contents of a local text file."""
    print(f"--- [ACTION] Reading Local File: {filename} ---")
    try:
        with open(filename, 'r') as file:
            return file.read()
    except Exception as e:
        return f"Error: {e}"

@tool("read_pdf_file")
def read_pdf_file(filename: str):
    """Read and extract all text from a local PDF file."""
    print(f"--- [ACTION] Reading PDF File: {filename} ---")
    try:
        reader = PdfReader(filename)
        pages = [page.extract_text() or "" for page in reader.pages]
        text = "\n\n".join(pages).strip()
        if not text:
            return f"No extractable text found in {filename}."
        return text
    except Exception as e:
        return f"Error: {e}"

@tool("run_python_code")
def run_python_code(code: str):
    """Execute a snippet of Python code and return its printed output.
    Use this for math, statistics, or any computation that is more reliable to
    compute than to reason about. The code MUST print() its final result."""
    print(f"--- [ACTION] Running Python Code ---\n{code}\n------------------------------------")
    try:
        # Run in a subprocess for isolation and a hard timeout: LLM-generated
        # code can loop forever or crash, and we don't want that to hang or
        # take down the agent process.
        result = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True,
            text=True,
            timeout=15,
        )
        if result.returncode != 0:
            # Surface the traceback so the agent can read the error and retry.
            return f"Error (exit {result.returncode}): {result.stderr.strip()}"
        output = result.stdout.strip()
        if not output:
            return "Code ran successfully but produced no output. Remember to print() your result."
        return output
    except subprocess.TimeoutExpired:
        return "Error: Code execution timed out (15s limit)."
    except Exception as e:
        return f"Error: {e}"

@tool("send_slack_message")
def send_slack_message(message: str):
    """Send a message to a Slack channel via an incoming webhook.
    Use this to post a notification, status update, or summary to the team."""
    print(f"--- [ACTION] Sending Slack Message ---\n{message}\n------------------------------------")
    # Read the webhook from the environment — never hard-code a credential.
    webhook_url = os.environ.get("SLACK_WEBHOOK_URL")
    if not webhook_url:
        return (
            "Error: SLACK_WEBHOOK_URL is not set. Create an incoming webhook at "
            "https://api.slack.com/messaging/webhooks and export it, e.g. "
            "export SLACK_WEBHOOK_URL='https://hooks.slack.com/services/...'."
        )
    try:
        response = requests.post(
            webhook_url,
            json={"text": message},
            timeout=10,
        )
        # Slack returns HTTP 200 with the literal body "ok" on success.
        if response.status_code == 200 and response.text == "ok":
            return "Message sent to Slack successfully."
        return f"Error: Slack returned {response.status_code}: {response.text}"
    except requests.exceptions.RequestException as e:
        return f"Error: {e}"

@tool("write_to_file")
def write_to_file(content: str, filename: str):
    """Write text to a local file to create a permanent record."""
    print(f"--- [ACTION] Writing to File: {filename} ---")
    try:
        with open(filename, 'w') as file:
            file.write(content)
        return f"Successfully archived to {filename}"
    except Exception as e:
        return f"Error: {e}"
