import sys
import os

# 1. FIX THE PATH: Tell Python to look in the root folder for tools.py
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(parent_dir)

print("--- DEBUG: LOADING TECH SKEPTIC VERSION 4.0 ---")

# 2. IMPORTS
from tools import search_internet
from crewai import Agent, Task, Crew, Process

# 3. DEFINE THE AGENT
# v4.0 rewrite (see the persona-steering field note). The original "cynical...
# hates hype... expose" persona backfired two ways: the charged language tripped
# the small model into simulated tool calls and hallucination (violating the
# "boring prompting" principle), and the "two independent sources" rule was
# impossible to honor honestly because search_internet returns body text with no
# source identity -- so the model fabricated citations to satisfy its own rule.
# This version uses neutral, procedural language and a hard grounding constraint:
# assess ONLY the claims that actually appear in the retrieved text, and never
# invent companies, sources, or breakthroughs.
skeptic = Agent(
    role="Technology Due-Diligence Reviewer",
    goal="Judge whether specific AI-agent claims are substantiated by the retrieved evidence or are unsupported marketing.",
    backstory=(
        "You are a careful technology reviewer. You assess each claim strictly "
        "against the evidence in front of you, and you work only from the text your "
        "search tool returns. You never introduce companies, products, "
        "breakthroughs, sources, dates, or quotes that are not present in those "
        "results. When the retrieved text is only promotional and offers no "
        "supporting detail, you say so plainly and treat the claim as "
        "unsubstantiated. You would rather report 'insufficient evidence' than "
        "invent support for a claim."
    ),
    tools=[search_internet],
    llm="ollama/llama3.1",
    verbose=True,
    allow_delegation=False
)

# 4. DEFINE THE TASK
critical_task = Task(
    description=(
        "Use the search_internet tool to search for 'AI Agents 2024' news. Then, "
        "working ONLY from the text the tool returned, identify up to 3 distinct "
        "claims that actually appear in those results. For each claim, judge "
        "whether the returned text substantiates it or is just promotional "
        "language. Do not add claims, companies, or sources that are not in the "
        "search results. If the results contain fewer than 3 substantive claims, "
        "report only what is there and say the evidence was thin.\n"
        "Judge evidence, not confidence: treat superlative or aspirational phrasing "
        "('most advanced', 'revolutionary', 'will lead to', 'game-changer') as a "
        "marketing signal, NOT as proof. Label a claim 'Substantiated' only when the "
        "retrieved text gives a concrete mechanism, benchmark, number, or named "
        "result — never merely because the wording sounds confident."
    ),
    expected_output=(
        "A numbered list with ONE line per claim, each line in exactly this "
        "format:\n"
        "  N. [Substantiated] <claim> -- <one-line reason from the retrieved text>\n"
        "  N. [Unsubstantiated (marketing)] <claim> -- <one-line reason>\n"
        "Every claim gets its own bracketed label on its own line; never group "
        "claims under a single heading. The label must agree with the reason: use "
        "[Substantiated] only when the reason cites a concrete mechanism, "
        "benchmark, number, or named result from the text -- if the reason says the "
        "evidence is thin, absent, or promotional, the label must be "
        "[Unsubstantiated (marketing)]. Finish with one final line: "
        "'Overall: <thin|mixed|solid> evidence.'"
    ),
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
