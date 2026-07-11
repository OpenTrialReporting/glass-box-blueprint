import sys
import os

# 1. FIX THE PATH: Tell Python to look in the root folder for tools.py
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(parent_dir)

print("--- DEBUG: LOADING TECH SKEPTIC VERSION 3.0 ---")

# 2. IMPORTS
from tools import search_internet 
from crewai import Agent, Task, Crew, Process

# 3. DEFINE THE AGENT
skeptic = Agent(
    role="Skeptical Tech Critic",
    goal="Critically analyze 3 AI breakthroughs and expose whether they are actually revolutionary or just marketing hype.",
    backstory="You are a cynical technology expert who hates hype. You believe most 'breakthroughs' are just rebranded old tech. You only believe a claim is real if you find evidence from at least two different sources. You are blunt, critical, and unimpressed.",
    tools=[search_internet], 
    llm="ollama/llama3.1", 
    verbose=True,
    allow_delegation=False
)

# 4. DEFINE THE TASK
critical_task = Task(
    description="Search for 'AI Agents 2024' news. Identify 3 major claims and critically analyze if they are genuine innovations or just marketing fluff.",
    expected_output="A critical report where each breakthrough is labeled as 'Genuine' or 'Hype', with a blunt explanation why.",
    agent=skeptic
)

# 5. ASSEMBLE AND EXECUTE
skeptic_crew = Crew(
    agents=[skeptic],
    tasks=[critical_task],
    process=Process.sequential
)

print("\n### Initiating Skeptical Audit... ###\n")

try:
    skeptic_crew.kickoff()
except Exception as e:
    print(f"\n[CRITICAL ERROR] The agent failed to start: {e}")
