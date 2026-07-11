from crewai import Agent, Task, Crew, Process
from crewai.tools import tool
from duckduckgo_search import DDGS

# 1. Define a Custom Tool
@tool("search_internet")
def search_internet(query: str):
    """Search the internet for the latest information on a given topic."""
    print(f"--- Searching for: {query} ---")
    try:
        with DDGS() as ddgs:
            results = [r['body'] for r in ddgs.text(query, max_results=3)]
            return "\n\n".join(results)
    except Exception as e:
        return f"Error searching the internet: {e}"

# 2. Define the Agent
# Instead of passing an object, we pass the string "ollama/model_name"
# CrewAI will automatically route this to your local Ollama instance.
researcher = Agent(
    role='Senior Market Analyst',
    goal='Find and summarize the 3 most important breakthroughs in AI agents from the last 6 months',
    backstory='You are a world-class tech analyst. You excel at filtering noise and finding actual signal in tech news.',
    tools=[search_internet], 
    llm="ollama/llama3.1", # <--- MAGIC STRING HERE
    verbose=True,
    allow_delegation=False
)

# 3. Define the Task
research_task = Task(
    description='Search for recent news on "AI Agents 2024". Identify the top 3 breakthroughs and explain why they matter.',
    expected_output='A bulleted list of 3 breakthroughs, each with a 2-sentence explanation of its impact.',
    agent=researcher
)

# 4. Assemble the Crew
crew = Crew(
    agents=[researcher],
    tasks=[research_task],
    process=Process.sequential
)

# Execute!
print("\n### Starting the Agent... ###\n")
try:
    result = crew.kickoff()
    print("\n\n########################")
    print("## FINAL RESULT ##")
    print("########################\n")
    print(result)
except Exception as e:
    print(f"\nAn error occurred: {e}")

