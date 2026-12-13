# Safe Change Agent result

Source: https://github.com/mahmoudchebbani/safe-change-agent/blob/main/README.md
Source: https://github.com/mahmoudchebbani/safe-change-agent/blob/main/app.py
Source: https://github.com/mahmoudchebbani/safe-change-agent/blob/main/src/safe_change_agent/agent.py

Run outcome: real local Streamlit chat UI and real read-only codebase tools over the pinned target repository (`aws-samples/serverless-eda-insurance-claims-processing`), with a deterministic local `FunctionModel` replacing the external LLM call using the repository's checked-in evaluation response.

Run command:

```bash
uv sync --all-extras
./scripts/fetch_targets.sh
SAFE_CHANGE_LOCAL_DEMO=1 OPENAI_API_KEY=sk-local-demo \
uv run streamlit run app.py \
  --server.headless true \
  --server.address 127.0.0.1 \
  --server.port 8642 \
  --browser.gatherUsageStats false
```

Inputs and fixtures:

- Cloned the documented pinned target repository `aws-samples/serverless-eda-insurance-claims-processing` at commit `ccabee3ead4b7de7fd815d1b13ed0197d851519e` via `./scripts/fetch_targets.sh` so `list_files`, `search_code`, `read_file`, and `search_docs` ran against real target files and EventCatalog docs.
- Submitted the question "Who listens for ClaimAccepted?" in the Streamlit chat input.
- Replayed the tool calls and cited answer for that question from the repository's checked-in `eval/results_bedrock_haiku45_smoke5.json`.

Mocks and skipped integrations:

- Patched `src/safe_change_agent/agent.py` in the isolated temporary checkout to add a `SAFE_CHANGE_LOCAL_DEMO=1` branch using PydanticAI's `FunctionModel` (with `stream_function`) so the real codebase tools execute locally and the checked-in eval answer is returned without contacting an external LLM.
- OpenAI API, Amazon Bedrock, Amazon Bedrock AgentCore Runtime, and Logfire (no `LOGFIRE_TOKEN` set) were not contacted.

Screenshots:

- `safe-change-agent-chat.png` (1440x1135) - Safe Change Agent Streamlit chat UI showing the question "Who listens for ClaimAccepted?", 4 executed tool calls, the cited answer referencing `lib/claims-processing-stack.ts:110-127`, `lib/services/notifications/app/handlers/notifications.js`, `lib/services/notifications/infra/notifications-service.ts:101-106`, `event-catalog/events/ClaimAccepted/index.mdx`, and `react-claims/src/Updates.js:46-51`, thumbs-up/down feedback controls, and the sidebar cost and session panel.

Suggested figure alt and figcaption:

- alt: Safe Change Agent Streamlit chat UI answering Who listens for ClaimAccepted with file and line citations, tool call count, session cost, and feedback buttons
- figcaption: Safe Change Agent local Streamlit UI with real codebase tools and a deterministic mock model replaying a checked-in ClaimAccepted answer with file:line citations

Limitations:

- No public deployment URL was listed in the repository README (the remote AgentCore deployment requires AWS credentials).
- The answer text came from the repository's checked-in evaluation record via a local `FunctionModel` rather than a live OpenAI or Bedrock inference call; the displayed token counts and cost reflect PydanticAI's `FunctionModel` usage accounting rather than live model billing.
