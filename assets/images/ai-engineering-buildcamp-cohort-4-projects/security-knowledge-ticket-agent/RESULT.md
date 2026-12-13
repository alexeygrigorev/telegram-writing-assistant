# Enterprise Security Knowledge and Ticket Resolution Agent result

Source: https://github.com/binayokbhowmikxp/security-knowledge-ticket-agent/blob/feature/streamlit-ui/README.md
Source: https://github.com/binayokbhowmikxp/security-knowledge-ticket-agent/blob/feature/streamlit-ui/app.py
Source: https://github.com/binayokbhowmikxp/security-knowledge-ticket-agent/blob/feature/streamlit-ui/pam_agent_pydantic.py

Run outcome: real local Streamlit UI and real local PydanticAI tool retrieval with a deterministic local FunctionModel replacement for OpenAI.

Run command:

```bash
git clone --depth 1 --branch feature/streamlit-ui https://github.com/binayokbhowmikxp/security-knowledge-ticket-agent.git /tmp/c4-5-security-knowledge-ticket-agent
cd /tmp/c4-5-security-knowledge-ticket-agent
uv sync
OPENAI_API_KEY=sk-local-demo PAM_LOCAL_DEMO=1 uv run streamlit run app.py \
  --server.headless true \
  --server.address 127.0.0.1 \
  --server.port 8649 \
  --browser.gatherUsageStats false
```

Inputs and fixtures:

- Question from README.md: "Password rotation failed on LNX-001 shortly after onboarding. Investigate the issue and check whether similar incidents were reported previously."
- Checked-in synthetic PAM datasets queried through the real local minsearch tools: `data/pam_assets.json` (`LNX-001`), `data/pam_knowledge.json` (`ONB-001`, `ONB-004`, `ROT-001`, `ROT-002`, `ROT-004`), and `data/pam_tickets.json` (`TKT-001`, `TKT-003`, `TKT-009`, `TKT-013`).

Mocks and skipped integrations:

- OpenAI (`gpt-4o-mini`) was not contacted. A temporary checkout-only `PAM_LOCAL_DEMO=1` hook in `pam_agent_pydantic.py` supplied a PydanticAI `FunctionModel` that invoked the three real local tools (`get_asset_details`, `search_documentation`, `search_past_tickets`) and returned a deterministic evidence-cited response using the retrieved IDs and synthetic token counts.
- Logfire was not contacted (`LOGFIRE_TOKEN` unset; sidebar shows Logfire export disabled).
- `OPENAI_API_KEY=sk-local-demo` was a non-credential placeholder used only to unlock the Streamlit chat input widget.

Screenshots:

- `pam-ticket-investigation.png` (1320x1380) - real Streamlit chat UI showing the LNX-001 password rotation investigation question, the unverified-output notice, the structured response with bracketed citations (`[LNX-001]`, `[ROT-001]`, `[ONB-004]`, `[ROT-002]`, `[ROT-004]`, `[TKT-001]`, `[TKT-003]`, `[TKT-009]`, `[TKT-013]`), the expanded Agent activity panel listing all three completed tool calls and their retrieved evidence IDs, and the sidebar token/cost totals.

Suggested figure text:

- alt: PAM Knowledge and Ticket Agent Streamlit interface showing an LNX-001 password rotation investigation with cited inventory, documentation, and historical ticket evidence plus expanded tool activity
- figcaption: PAM Knowledge and Ticket Agent Streamlit interface showing an LNX-001 password rotation investigation with cited synthetic inventory, documentation, and historical ticket evidence and expanded tool activity (local deterministic model mock over real repository retrieval)

Limitations:

- The answer prose and token usage counts came from a deterministic local PydanticAI FunctionModel rather than a live OpenAI gpt-4o-mini call, while tool execution, minsearch retrieval, evidence ID extraction, citation checks, and Streamlit rendering ran the real repository code.
- No live enterprise PAM platform, ticketing system, or Logfire instance was contacted.
