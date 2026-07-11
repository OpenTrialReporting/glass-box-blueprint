# 🧪 Phase 1: Developer Comfort

## Key Insights
- **Virtual Environments:** Crucial for avoiding "System Python" conflicts on macOS.
- **The "Magic String" Pattern:** Using `ollama/model_name` is more stable than importing complex LLM objects when using multi-framework stacks.

## Tools Explored
- **Ollama:** Handles the weights and the API server.
- **CrewAI:** Handles the role-playing and task delegation.
- **DuckDuckGo-Search:** Provides the agent with a window to the real world.

## Mechanics Observed
- **The Handshake:** The script sends a request $\rightarrow$ Ollama processes $\rightarrow$ The agent decides to call a tool $\rightarrow$ Python executes the tool $\rightarrow$ result is sent back to Ollama.

## Next Steps
- [ ] Setup Cursor IDE.
- [ ] Install and run first Jupyter Notebook for the agent.

