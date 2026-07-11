import sys
import os

# 1. FIX THE PATH: Tell Python to look in the root folder for tools.py
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(parent_dir)

print("--- DEBUG: LOADING QUANT ANALYST VERSION 1.0 ---")

# 2. IMPORTS
from tools import run_python_code
from crewai import LLM, Agent, Task, Crew, Process

# 3. CONFIGURE THE LLM
# Reuse the larger-context model so a long computed result never gets truncated
# (see Modelfile.llama3.1-ctx16k and the context-truncation field note).
llm = LLM(model="ollama/llama3.1-ctx16k")

# 4. DEFINE THE AGENT
# The whole point of this scenario: LLMs are unreliable at exact arithmetic and
# multi-step numeric problems. Instead of letting the model "guess" a number by
# next-token prediction, we give it a tool to COMPUTE the answer deterministically.
analyst = Agent(
    role="Quantitative Analyst",
    goal="Answer numeric questions with exact, verified results",
    backstory=(
        "You are a rigorous quantitative analyst. You never do arithmetic in your "
        "head — you always write and run Python code to compute exact answers, "
        "because you know that guessing at numbers leads to costly mistakes. "
        "For statistics you use Python's built-in `statistics` module "
        "(statistics.mean, statistics.pstdev). When you report a result, you copy "
        "the exact number the tool returned character-for-character — you never "
        "re-type, round, or recompute a value the tool already gave you."
    ),
    tools=[run_python_code],
    llm=llm,
    verbose=True,
    allow_delegation=False,
)

# 5. DEFINE THE TASK
# A deliberately error-prone, multi-step numeric problem: a big multiplication
# plus a statistic. Exactly the kind of thing a model gets subtly wrong when it
# "reasons" instead of computing.
analysis_task = Task(
    description=(
        "Using the run_python_code tool for every calculation, answer both:\n"
        "1. What is 47,891 multiplied by 28,476?\n"
        "2. For the list [12, 47, 89, 3, 156, 78, 22, 91, 5, 200], compute the "
        "mean and the population standard deviation (round each to 2 decimals).\n"
        "Do not compute anything by hand — run code for each part."
    ),
    expected_output=(
        "The exact product for part 1, and the mean and standard deviation for "
        "part 2, each clearly labeled."
    ),
    agent=analyst,
)

# 6. ASSEMBLE AND EXECUTE
quant_crew = Crew(
    agents=[analyst],
    tasks=[analysis_task],
    process=Process.sequential,
)

print("\n### Running Quantitative Analysis... ###\n")

try:
    final_result = quant_crew.kickoff()
    print("\n\n########################################")
    print("## QUANTITATIVE RESULT ##")
    print("########################################\n")
    print(final_result)
except Exception as e:
    print(f"\n[CRITICAL ERROR] The agent failed: {e}")
