# Food Security Agent result

Source: https://github.com/26th247/food-security-agent/blob/main/app.py

Run outcome: real local Streamlit UI with the repository's 8 Somalia IPC/FSNAU/WFP PDF reports indexed by `minsearch` and a deterministic local PydanticAI `FunctionModel` calling the real `search_reports` tool.

Run command:

```bash
uv sync --group dev
OPENAI_API_KEY=sk-local-demo LOCAL_DEMO_MOCK=1 uv run streamlit run app.py --server.headless true --server.address 127.0.0.1 --server.port 8669 --browser.gatherUsageStats false
```

Inputs and fixtures:

- The 8 official PDF reports checked into `data/` (`ipc_somalia_jul_dec2026_report.pdf`, `fsnau_post_gu_2026_nutrition_summary.pdf`, etc.) indexed locally via `create_report_tools(DATA_DIR, use_cache=True)`.
- Question entered in the Streamlit chat input: `"What is driving food insecurity in Bay region this season?"`.

Mocks and skipped integrations:

- OpenAI (`openai:gpt-4o-mini`) was not contacted. In the temporary `/tmp/c4-6-food-security-agent` checkout only, `app.py` was patched under `LOCAL_DEMO_MOCK=1` to use a PydanticAI `FunctionModel` that invokes the real `search_reports` tool (`query="Bay region food insecurity Gu 2026"`) and then formats a `ChatResponse` from the retrieved IPC/FSNAU passages.
- Logfire (`LOGFIRE_TOKEN`) was not configured; `send_to_logfire="if-token-present"` kept tracing local.

Screenshots:

- `food-security-agent-result.png` (`1440x675`) - Streamlit chat interface showing the sidebar (`Food Security Analyst`, `Somalia IPC / FSNAU / WFP reports`, `Clear conversation`), the analyst question about Bay region, the cited 3-bullet response referencing the July-December 2026 IPC analysis and 2026 Post Gu nutrition summary, thumbs up/down feedback buttons, and three suggested follow-up buttons.

Suggested figure metadata:

- `alt`: `Food Security Analyst Streamlit chat UI showing a cited answer on Bay region food insecurity and malnutrition with suggested follow-up questions`
- `figcaption`: `Food Security Agent Streamlit UI running against the 8 local Somalia IPC/FSNAU/WFP PDF reports with a deterministic local model calling search_reports, showing cited findings for Bay region and suggested follow-ups.`

Limitations:

- The LLM synthesis step used a deterministic `FunctionModel` over the real `search_reports` output rather than a live OpenAI `gpt-4o-mini` call.
