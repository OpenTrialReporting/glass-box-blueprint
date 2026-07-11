# 📓 Observation Log & Troubleshooting

This journal records the real-world friction, technical hurdles, and behavioral breakthroughs encountered while building a modular, local AI agent system.

## 🛠️ Technical Troubleshooting
*Focus: Resolving environment, dependency, and architectural conflicts.*

| Module | Milestone | Issue | Observation | Resolution |
| :--- | :--- | :--- | :--- | :--- |
| **Infrastructure** | Env Setup | `zsh: command not found: pip` | macOS does not map `pip` to `pip3` by default. | Used `python3 -m pip` and implemented `venv`. |
| **Infrastructure** | Version Control | `TypeError: unsupported operand` | CrewAI requires Python 3.10+ for type hinting (`\|`) unsupported in Python 3.9. | Installed Python 3.12 via Homebrew. |
| **Tooling** | Custom Search | `ModuleNotFoundError: ddgs` | LangChain wrapper was incompatible with library updates. | Built a custom `@tool` using `DDGS` directly. |
| **Tooling** | LLM Integration | `Pydantic ValidationError` | Conflict between `langchain_ollama` and CrewAI types. | Implemented the "Magic String" `ollama/llama3.1`. |
| **Tooling** | API Update | `AttributeError: ... start()` | CrewAI v0.5.0 renamed the execution method. | Updated method call to `.kickoff()`. |
| **Architecture** | Modularization | `ModuleNotFoundError: tools` | Subfolder scripts couldn't see the root `tools.py`. | Implemented `sys.path.append` logic in scenario files. |
| **Architecture** | State Sync | `ValidationError: role missing` | Editor content wasn't saved to disk before execution. | Confirmed `Cmd + S` requirement before terminal run. |
| **Behavioral** | Multi-Agent | **Tool Simulation/Safety** | Agent "roleplayed" tool calls as JSON instead of executing them and refused "secrets." | Re-framed personas as "Compliance Auditor" and "Administrator" using neutral, boring language. |

---

## 🏗️ Architectural Evolution
*Focus: Shifting from "Scripts" to "Systems."*

### The Transition: Monolithic $\rightarrow$ Modular
Initially, the system was built as a single `agent.py` file. This proved inefficient for testing different personas and managing tool logic.

**The Solution:**
- **`tools.py` (The Hands):** A centralized toolbox where all capabilities (Internet Search, File Read, File Write) are defined once.
- **`scenarios/` (The Brains):** A directory of lightweight scripts that import the toolbox and define specific roles and goals.
- **Benefit:** This allows for instant A/B testing of agent personas without duplicating the "plumbing" code.

---

## 🧠 Behavioral Insights
*Focus: Understanding the "Mechanics" of LLM reasoning and agent steering.*

### Experiment 1: Persona Steering (Analyst vs. Skeptic)
**Scenario:** The same agent was tasked with researching AI breakthroughs using the same search tool and model (Llama 3.1).
- **Analyst Persona:** Objective, professional, and accepting of claims.
- **Skeptical Persona:** Cynical, anti-hype, and demanding of multiple sources.

**Observation:** The "Skeptical" agent didn't just change its tone; it changed its **filtering criteria**. It actively looked for discrepancies and labeled results as "Hype" or "Genuine."
**The Mechanic:** The **Backstory** in CrewAI acts as a set of behavioral constraints that steer the model's internal reasoning process during the synthesis phase.

### Experiment 2: Local RAG (The Corporate Spy)
**Scenario:** An agent given two tools—global web search and local file access—to investigate a fictional "Project X-12."
**Observation:** The agent successfully navigated a "null" result from the web and shifted its reliance to the local file. It then performed a **Gap Analysis**, contrasting the public silence with the internal "secrets."
**The Mechanic:** Providing a local file-reading tool grounds the LLM in "Private Truths," transforming it from a general-purpose chatbot into a specialized internal analyst.

### Experiment 3: Multi-Agent Handoff & Truth Conflict
**Scenario:** A two-agent team (Administrator $\rightarrow$ Writer) tasked with cross-referencing a fake "Project X-12" local file against the web.
**Observation:** The agent successfully executed the hand-off, but encountered a **Truth Conflict**. It found a real-world historical "Project X-12" (USAF 1950s) on the web and prioritized this "Strong Truth" over the "Weak Truth" in the local text file.
**The Mechanic:** This demonstrates **Saliency Bias**. LLMs often favor high-confidence training data or broad web results over small, local context unless explicitly told to prioritize the local data as the "Absolute Truth."

***

### 💡 Final Summary for the Community
Building local agents is less about the "perfect prompt" and more about the **perfect loop**. By combining a local inference engine (Ollama), a structured framework (CrewAI), and custom-built tools, we can create a "Glass Box" system where the AI's reasoning is transparent, its data is private, and its capabilities are modular.
