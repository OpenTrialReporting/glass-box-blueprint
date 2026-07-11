import sys
import os

# 1. FIX THE PATH: Tell Python to look in the root folder for tools.py
# This looks for the folder one level above the current script
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(parent_dir)

print("--- DEBUG: LOADING SCRIPT VERSION 3.0 ---")

# 2. IMPORTS
from tools import search_internet 
from crewai import Agent, Task, Crew, Process

# 3. DEFINE THE AGENT
# We use a clean dictionary-style call to ensure Pydantic sees the 'role'
analyst = Agent(
    role="Senior Market Analyst",
    goal="Find and summarize the 3 most important breakthroughs in AI agents from the last 6 months",
    backstory="You are a world-class tech analyst. You excel at filtering noise and finding actual signal in tech news. Your reports are objective and concise.",
    tools=[search_internet], 
    llm="ollama/llama3.1", 
    verbose=True,
    allow_delegation=False
)

# 4. DEFINE THE TASK
analysis_task = Task(
    description="Search for recent news on 'AI Agents 2024'. Identify the top 3 breakthroughs and explain why they matter to the industry.",
    expected_output="A professional bulleted list of 3 breakthroughs, each with a 2-sentence explanation of its impact.",
    agent=analyst
)

# 5. ASSEMBLE AND EXECUTE
market_crew = Crew(
    agents=[analyst],
    tasks=[analysis_task],
    process=Process.sequential
)

print("\n### Initiating Market Analysis... ###\n")

try:
    market_crew.kickoff()
except Exception as e:
    print(f"\n[CRITICAL ERROR] The agent failed to start: {e}")
