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
| **Tooling** | PDF Parsing | Hallucinated summaries | Agent given a long PDF via `read_pdf_file` produced a plausible-sounding but wrong summary (described "images and diagrams" instead of the paper's actual content). | Traced to context-window truncation — see "Experiment 4" below. |
| **Infrastructure** | Ollama Context Window | `num_ctx` overrides silently ignored | CrewAI's `ollama/<model>` LLM strings route through Ollama's OpenAI-compatible endpoint (`/v1/chat/completions`), which does not honor per-request `num_ctx` in any form (top-level kwarg, `additional_params`, `extra_body`, `options` — none worked), even after restarting the Ollama server with a larger default context. | Bake `num_ctx` into a custom model via a Modelfile (`ollama create llama3.1-ctx16k -f Modelfile.llama3.1-ctx16k`) and reference that model name instead. |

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

### Experiment 4: Silent Context-Window Truncation (The Document Summarizer)
**Scenario:** A `Document Summarizer` agent was given the new `read_pdf_file` tool and asked to summarize "Attention Is All You Need" (~39,600 characters / ~10,200 tokens of extracted text).
**Observation:** The agent's first attempts produced a confident, well-formatted, but factually wrong summary — describing "a series of images and diagrams" rather than the paper's actual content (the Transformer architecture, self-attention, BLEU results). The hallucinated text closely matched only the *tail* of the extracted PDF text (Figure 3-5 captions), suggesting the model never saw the beginning of the document at all.
**Root Cause:** Ollama defaults to a ~2048-token context window. The tool's ~10,200-token output was silently truncated before reaching the model — "silently" in the sense that no error was raised; the LLM simply received a partial prompt and confabulated a plausible-sounding completion from the fragment it had.
**The Trap:** Passing a larger `num_ctx` through CrewAI's `LLM(...)` constructor (as a top-level kwarg, or nested in `additional_params`/`extra_body`/`options`) had **no effect**, because CrewAI's `ollama/<model>` model strings route through Ollama's OpenAI-compatible endpoint (`/v1/chat/completions`), which ignores per-request `num_ctx` regardless of how it's passed. This held true even after restarting the Ollama server itself with a larger default context (`-c 16384`).
**The Fix:** Bake the desired context length into a custom Ollama model via a Modelfile:
```
FROM llama3.1
PARAMETER num_ctx 16384
```
then `ollama create llama3.1-ctx16k -f Modelfile.llama3.1-ctx16k` and reference `ollama/llama3.1-ctx16k` as the model name. Verified via direct API calls that this raises `/v1`'s effective prompt token limit from ~2050 to the full document length, and re-running the scenario produced an accurate summary.
**The Mechanic:** A model silently hitting a context ceiling doesn't fail loudly — it produces a normal-looking, confidently-worded answer based on whatever fits in the window. This is a sharper failure mode than a dropped tool call or refusal: the output *looks* trustworthy. Any tool whose output length isn't bounded (web search results, file reads, PDF extraction) carries this risk with every scenario in this repo that still uses a bare `"ollama/llama3.1"` string.

***

### 💡 Final Summary for the Community
Building local agents is less about the "perfect prompt" and more about the **perfect loop**. By combining a local inference engine (Ollama), a structured framework (CrewAI), and custom-built tools, we can create a "Glass Box" system where the AI's reasoning is transparent, its data is private, and its capabilities are modular.
