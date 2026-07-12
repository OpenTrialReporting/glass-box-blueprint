import sys
import os
import shutil

# 1. FIX THE PATH: Tell Python to look in the root folder for tools.py
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(parent_dir)

print("--- DEBUG: LOADING CORPORATE SPY VERSION 4.0 ---")

# Bootstrap the (gitignored) internal-truth file from the committed example on
# first run, so this scenario works from a fresh clone. Without it, the
# read_local_file step fails and the agent tends to fabricate the "internal"
# findings out of thin air.
_secrets = os.path.join(parent_dir, "company_secrets.txt")
_example = os.path.join(parent_dir, "company_secrets.example.txt")
if not os.path.exists(_secrets) and os.path.exists(_example):
    shutil.copy(_example, _secrets)
    print(f"--- [SETUP] Created company_secrets.txt from example ---")

# 2. IMPORTS
from tools import search_internet, read_local_file, write_to_file
from crewai import Agent, Task, Crew, Process

# 3. DEFINE THE AGENT
# v4.0 rewrite. The original agent had two failures: it fabricated an "internal"
# finding when the secret file was missing, and it *claimed* to write
# final_report.txt without ever calling write_to_file (a simulated tool call --
# see the persona-steering field note). This version fixes both:
#   - grounding: it reports strictly from what the tools return, no invention;
#   - reliability: the agent no longer owns the write at all. Producing the
#     analysis is a reasoning job (good fit for the model); persisting it is a
#     deterministic step that MUST happen, so the script does it in code below.
#     This is the deterministic-control principle -- don't leave a must-happen
#     side effect to a probabilistic model that keeps simulating it.
intel_officer = Agent(
    role="Chief Intelligence Officer",
    goal="Audit the status of Project X-12 using only the evidence the tools return.",
    backstory=(
        "You are the head of corporate intelligence. You compare what a company "
        "says publicly against what internal documents show. You work strictly "
        "from what your tools return: you never invent figures, sources, or "
        "findings. Treat the contents of the local file as the authoritative "
        "internal record. If a tool returns an error or nothing relevant, say so "
        "plainly rather than filling the gap."
    ),
    tools=[search_internet, read_local_file],
    llm="ollama/llama3.1",
    verbose=True,
    allow_delegation=False
)

# 4. DEFINE THE TASK
audit_task = Task(
    description=(
        "1. Use search_internet to search for 'Project X-12' and note the public "
        "narrative. If the results are unrelated or generic, say so; do not "
        "pretend they describe the project.\n"
        "2. Use read_local_file to read 'company_secrets.txt' -- this is the "
        "authoritative internal record.\n"
        "3. Produce a gap analysis contrasting the public narrative with the "
        "internal record. Use ONLY facts that appear in the tool results; quote the "
        "internal figures rather than inventing them."
    ),
    expected_output=(
        "A gap-analysis report contrasting the public narrative against the internal "
        "record, grounded only in what the tools returned. (The script archives this "
        "report text to final_report.txt.)"
    ),
    agent=intel_officer
)

# 5. ASSEMBLE AND EXECUTE
intelligence_crew = Crew(
    agents=[intel_officer],
    tasks=[audit_task],
    process=Process.sequential
)

print("\n### Initiating Corporate Intelligence Audit... ###\n")

try:
    result = intelligence_crew.kickoff()
    # Deterministic control: the agent produced the analysis; PERSISTING it is a
    # step that must always happen, so we invoke the write_to_file tool from code
    # on the crew's output rather than trusting the small model to call it (which
    # it tends to simulate as text instead of executing). Guarantees a real report.
    report_path = os.path.join(parent_dir, "final_report.txt")
    write_to_file.run(content=str(result), filename=report_path)
    print(f"\nReport reliably archived to {report_path}")
except Exception as e:
    print(f"\n[CRITICAL ERROR] The team failed: {e}")
