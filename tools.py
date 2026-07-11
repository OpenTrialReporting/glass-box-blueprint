import subprocess
import sys

from crewai.tools import tool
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
