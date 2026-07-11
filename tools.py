from crewai.tools import tool
from duckduckgo_search import DDGS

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
