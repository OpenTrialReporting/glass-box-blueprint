# 📓 Observation Log & Troubleshooting

This journal records the real-world friction and breakthroughs encountered while building local agents.

| Date | Phase | Event/Error | Observation | Resolution |
| :--- | :--- | :--- | :--- | :--- |
| Day 1 | 1 | `zsh: command not found: pip` | macOS doesn't map `pip` to `pip3` by default. | Used `python3 -m pip` and moved to Virtual Env. |
| Day 1 | 1 | `TypeError: unsupported operand type` | CrewAI requires Python 3.10+ for type hinting (`|`). | Installed Python 3.12 via Homebrew. |
| Day 1 | 1 | `ModuleNotFoundError: No module named 'ddgs'` | LangChain wrapper for DuckDuckGo was outdated/broken. | Built a `@tool` custom function using `DDGS` directly. |
| Day 1 | 1 | `Pydantic ValidationError` | Conflict between `langchain_ollama` object and CrewAI's expected type. | Used the "Magic String" `llm="ollama/llama3.1"`. |
| Day 1 | 1 | `AttributeError: 'Crew' object has no attribute 'start'` | Version 0.5.0 of CrewAI renamed `.start()` to `.kickoff()`. | Updated method to `.kickoff()`. |
| | | | | |

