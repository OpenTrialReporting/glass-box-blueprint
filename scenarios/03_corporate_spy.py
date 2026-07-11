import sys
import os

# 1. FIX THE PATH: Tell Python to look in the root folder for tools.py
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(parent_dir)

print("--- DEBUG: LOADING CORPORATE SPY VERSION 3.0 ---")

# 2. IMPORTS
from tools import search_internet, read_local_file, write_to_file 
from crewai import Agent, Task, Crew, Process

# 3. DEFINE THE AGENT
intel_officer = Agent(
    role="Chief Intelligence Officer",
    goal="Audit the status of Project X-12 by synthesizing public and private data",
    backstory="You are the head of corporate intelligence. Your specialty is finding discrepancies between what a company says publicly and what is actually happening internally. You are thorough and prioritize evidence over claims.",
    tools=[search_internet, read_local_file, write_to_file], 
    llm="ollama/llama3.1", 
    verbose=True,
    allow_delegation=False
)

# 4. DEFINE THE TASK
audit_and_archive_task = Task(
    description=(
        "1. Conduct a web search for 'Project X-12' to establish the public narrative.\n"
        "2. Retrieve the internal truth by reading 'company_secrets.txt'.\n"
        "3. Perform a gap analysis between the public image and the internal reality.\n"
        "4. Archive the final findings into a document named 'final_report.txt'."
    ),
    expected_output="A confirmation message stating that the final audit report has been written to final_report.txt",
    agent=intel_officer
)

# 5. ASSEMBLE AND EXECUTE
intelligence_crew = Crew(
    agents=[intel_officer],
    tasks=[audit_and_archive_task],
    process=Process.sequential
)

print("\n### Initiating Corporate Intelligence Audit... ###\n")

try:
    intelligence_crew.kickoff()
except Exception as e:
    print(f"\n[CRITICAL ERROR] The agent failed to start: {e}")
