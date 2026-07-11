import sys
import os

# 1. FIX THE PATH: Tell Python to look in the root folder for tools.py
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(parent_dir)

print("--- DEBUG: LOADING TEAM NOTIFIER VERSION 1.0 ---")

# 2. IMPORTS
from tools import send_slack_message
from crewai import LLM, Agent, Task, Crew, Process

# 3. RESOLVE THE INPUT
# Pass the update topic as the first CLI argument, e.g.:
#   python scenarios/07_team_notifier.py "PDF and code-execution tools shipped"
if len(sys.argv) < 2:
    print('\nUsage: python scenarios/07_team_notifier.py "<what to announce>"')
    sys.exit(1)

topic = sys.argv[1]

# 4. CONFIGURE THE LLM
llm = LLM(model="ollama/llama3.1-ctx16k")

# 5. DEFINE THE AGENT
# Kept to a single tool and a single step on purpose: small local models are
# unreliable at multi-step tool orchestration (see the "tool vs. agent" field
# note), so this scenario composes one message and makes one tool call.
notifier = Agent(
    role="Team Notifier",
    goal="Post clear, concise status updates to the team's Slack channel",
    backstory=(
        "You write short, professional Slack updates — one or two sentences, no "
        "fluff. Once you have composed the message, you send it with the "
        "send_slack_message tool exactly once and report the tool's result."
    ),
    tools=[send_slack_message],
    llm=llm,
    verbose=True,
    allow_delegation=False,
)

# 6. DEFINE THE TASK
notify_task = Task(
    description=(
        f"Compose a brief, professional status update announcing: '{topic}'. "
        "Then send it to Slack using the send_slack_message tool."
    ),
    expected_output="Confirmation of whether the Slack message was sent successfully.",
    agent=notifier,
)

# 7. ASSEMBLE AND EXECUTE
notifier_crew = Crew(
    agents=[notifier],
    tasks=[notify_task],
    process=Process.sequential,
)

print(f"\n### Announcing: '{topic}'... ###\n")

# NOTE: This performs a real, outward-facing POST to whatever SLACK_WEBHOOK_URL
# points at. If the env var is unset, the tool returns a clear setup message
# instead of sending anything.
try:
    final_result = notifier_crew.kickoff()
    print("\n\n########################################")
    print("## NOTIFICATION RESULT ##")
    print("########################################\n")
    print(final_result)
except Exception as e:
    print(f"\n[CRITICAL ERROR] The agent failed: {e}")
