# 🧠 Agent Knowledge Base

This document serves as a conceptual reference for the principles and mechanics discovered during the development of this local agent system.

---

## 🏗️ Infrastructure & Environment
### Virtual Environments (venv)
- **Principle:** Local AI libraries (like CrewAI and Pydantic) often have strict and conflicting dependency requirements.
- **Insight:** Using a `venv` is non-negotiable on macOS to prevent "System Python" corruption and ensure that the correct Python version (3.12) is used for type-hinting support.

### The "Magic String" Connection
- **Principle:** Frameworks often struggle with the "type" of LLM object passed to them.
- **Insight:** Passing a string (`"ollama/llama3.1"`) allows the underlying LiteLLM layer to handle the connection, bypassing Pydantic validation errors and making the system more stable.

---

## 🛠️ Agentic Tooling (The "Hands")
### Tool Decoupling
- **Principle:** Agents should not be hard-coded to a specific library wrapper.
- **Insight:** By building a custom `@tool` using the raw `DDGS` library instead of a LangChain wrapper, we create a "resilient tool" that doesn't break when the larger framework updates.

### Local RAG (Retrieval Augmented Generation)
- **Principle:** An agent is only as good as the data it can access.
- **Insight:** Combining a web-search tool with a local file-reader creates a "Truth Gap Analysis" capability. This allows the agent to contrast public marketing (Web) with internal reality (Local File).

### Document Parsing
- **Principle:** Tools should handle the messy realities of real-world file formats, not just clean text.
- **Insight:** `read_pdf_file` (via `pypdf`) extracts text page-by-page and returns an explicit "no extractable text found" message for image-only/scanned PDFs, rather than silently returning an empty string. Callers (and the LLM) need a clear signal when a tool found nothing, versus when it succeeded with empty content.

---

## 🤖 Behavioral Engineering (The "Brain")
### Persona Steering
- **Principle:** The `backstory` is not just roleplay; it is a cognitive filter.
- **Insight:** Changing a persona from "Analyst" to "Skeptic" fundamentally changes the agent's **filtering criteria**. It shifts the agent from "Summarization mode" to "Verification mode."

### The ReAct Loop (Reason + Act)
- **The Handshake:** 
  1. **Input:** User gives a task.
  2. **Reasoning:** Agent decides it needs more info $\rightarrow$ "I need to search the web."
  3. **Action:** Agent calls the `search_internet` tool.
  4. **Observation:** The tool returns raw text from the web.
  5. **Synthesis:** Agent reads the text and decides if the goal is met or if another action is needed.

---

## 📂 System Architecture
### Modular Design
- **Principle:** Separate the "Capabilities" (Tools) from the "Execution" (Scenarios).
- **Insight:** Moving tools to a centralized `tools.py` allows for a "Scenario Library." This enables rapid A/B testing of different agents against the same set of tools without duplicating code.

## 🤖 Advanced Behavioral Mechanics
### The "Boring" Prompting Principle
- **Principle:** High-intensity words (Spy, Secret, Heist, Extract) trigger RLHF safety guardrails and can lead to "refusal" responses.
- **Insight:** Professional, neutral language (Audit, Compliance, Administration) reduces the likelihood of safety triggers and increases the reliability of tool execution.

### Saliency and Truth Conflict
- **Principle:** When an agent is presented with two conflicting pieces of information—one from a broad web search and one from a small local file—it may experience a "Truth Conflict."
- **Insight:** The model often defaults to the more "salient" (widely known/documented) information. To overcome this, the prompt must explicitly define the local data as the "Primary Source of Truth" (Grounding).

---

## 🧮 Infrastructure Limits & Failure Modes

### Silent Context-Window Truncation
- **Principle:** A model that silently truncates its input doesn't fail with an error — it produces a normal, confidently-worded answer based on whatever fit in the context window. This is more dangerous than an explicit failure, because the output *looks* trustworthy.
- **Insight:** Ollama's default context window (~2048 tokens) is easily exceeded by tool outputs like PDF text extraction, long web search results, or large local files. Watch for summaries that read fluently but seem to focus only on a narrow slice of the source (e.g., only the end of a document) — that's a signature of truncation, not a content problem.

### The "Magic String" Has a Blind Spot
- **Principle:** The `"ollama/<model>"` magic string (see above) is convenient, but it routes through Ollama's OpenAI-compatible endpoint (`/v1/chat/completions`), which does not honor per-request generation options like `num_ctx` — passing it via any of CrewAI's `LLM()` kwargs, `additional_params`, or `extra_body` has no effect, even if the Ollama server itself is started with a larger default context.
- **Insight:** To reliably control Ollama-specific parameters (like context length) from a CrewAI agent, bake them into a custom model definition via a Modelfile (`PARAMETER num_ctx 16384`) and reference that model by name, rather than trying to pass them at call time.
