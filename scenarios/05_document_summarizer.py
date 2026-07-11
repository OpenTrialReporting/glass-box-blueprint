import sys
import os

# 1. FIX THE PATH: Tell Python to look in the root folder for tools.py
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(parent_dir)

print("--- DEBUG: LOADING DOCUMENT SUMMARIZER VERSION 1.0 ---")

# 2. IMPORTS
from tools import read_pdf_file
from crewai import LLM, Agent, Task, Crew, Process

# 3. RESOLVE THE TARGET FILE
# Pass a path as the first CLI argument, e.g.:
#   python scenarios/05_document_summarizer.py path/to/document.pdf
if len(sys.argv) < 2:
    print("\nUsage: python scenarios/05_document_summarizer.py <path_to_pdf>")
    sys.exit(1)

pdf_path = sys.argv[1]

# 4. CONFIGURE THE LLM
# NOTE ON CONTEXT WINDOW: Ollama defaults to a small (~2048-token) context
# window, which silently truncates long tool outputs — a single research
# paper can easily extract to 10k+ tokens of text. CrewAI talks to Ollama
# through its OpenAI-compatible endpoint (/v1/chat/completions), which does
# NOT honor per-request num_ctx overrides in any form (tested against Ollama
# 0.31.2: neither top-level kwargs nor additional_params/extra_body/options
# changed the actual context length used, even after restarting the server
# with a larger default -c value).
#
# The fix that works: bake num_ctx into a custom model via a Modelfile, then
# point the LLM at that model. Create it once with:
#
#   ollama create llama3.1-ctx16k -f Modelfile.llama3.1-ctx16k
#
llm = LLM(model="ollama/llama3.1-ctx16k")

# 5. DEFINE THE AGENT
summarizer = Agent(
    role="Document Summarizer",
    goal="Read a PDF document and produce a clear, accurate summary of its contents",
    backstory="You are a meticulous research assistant who specializes in distilling long documents into their essential points. You never invent details that aren't in the source text.",
    tools=[read_pdf_file],
    llm=llm,
    verbose=True,
    allow_delegation=False,
)

# 6. DEFINE THE TASK
summarize_task = Task(
    description=(
        f"Use the read_pdf_file tool to read the document at '{pdf_path}'. "
        "Then produce a summary of its contents. Base the summary only on the "
        "extracted text; do not add outside information."
    ),
    expected_output=(
        "A concise summary (3-5 sentences or bullet points) covering the "
        "document's main topic and key points."
    ),
    agent=summarizer,
)

# 7. ASSEMBLE AND EXECUTE
summarizer_crew = Crew(
    agents=[summarizer],
    tasks=[summarize_task],
    process=Process.sequential,
)

print(f"\n### Summarizing '{pdf_path}'... ###\n")

try:
    final_result = summarizer_crew.kickoff()
    print("\n\n########################################")
    print("## DOCUMENT SUMMARY ##")
    print("########################################\n")
    print(final_result)
except Exception as e:
    print(f"\n[CRITICAL ERROR] The agent failed: {e}")
