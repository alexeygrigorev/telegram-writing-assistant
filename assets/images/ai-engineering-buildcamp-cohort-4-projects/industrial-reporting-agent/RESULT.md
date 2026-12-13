# Industrial Reporting Agent result

Source: https://github.com/a0010dev/ai-capstone-lab/blob/main/README.md
Source: https://github.com/a0010dev/ai-capstone-lab/blob/main/app.py
Source: https://github.com/a0010dev/ai-capstone-lab/blob/main/est_prog/capstone_reporting/quality_agent.py

Run outcome: real local Streamlit UI exercising the real PydanticAI agent, deterministic JSON quality tools, output validator, and local OpenTelemetry trace metadata, with a narrow FunctionModel replacement for the OpenAI API call.

Run command:

```bash
uv sync --frozen
OPENAI_API_KEY=sk-local-demo OPENAI_MODEL=gpt-4o-mini uv run --frozen streamlit run app.py \
  --server.headless true \
  --server.address 127.0.0.1 \
  --server.port 8673 \
  --browser.gatherUsageStats false
```

Inputs and fixtures:

- Bundled synthetic snapshot from the repository (`data/manufacturing_cases.json`, `data/defect_catalog.json`, and `data/quality_documents.json`, dataset `capstone-quality-demo`, snapshot `2026-04-02`).
- Interactive chat prompt entered via Playwright: `Which defect codes explain the high defect rate in January 2026?`

Mocks and skipped integrations:

- OpenAI Responses API (`gpt-4o-mini`) was replaced in the `/tmp` checkout (`est_prog/capstone_reporting/models.py`) with a deterministic PydanticAI `FunctionModel` that invoked the real async `analyze_quality` and `get_quality_evidence` tools and formatted their returned values while passing `require_evidence_metadata` output validation.
- Logfire remote ingestion was skipped (`LOGFIRE_TOKEN` unset, so `send_to_logfire="if-token-present"` kept OpenTelemetry span and trace generation strictly local).

Screenshots:

- `industrial-reporting-agent-breakdown.png` (1520x1500) - Streamlit quality assistant showing the January 2026 defect rate (`14.58%` across 48 TE passes), defect code breakdown table (`5152`, `5222`, `4131`), cited supporting quality documents (`ACP-900002-5222`, `OBS-900002-5222`), dataset and snapshot metadata, token/cost estimate, local trace ID, thumbs feedback controls, and suggested follow-up buttons.

Suggested figure caption:

- alt / figcaption: `Industrial Reporting Agent in Streamlit showing January 2026 defect code contributions, cited quality documents, dataset metadata, and trace details from the bundled synthetic snapshot`

Limitations:

- No public cloud deployment is claimed by the repository.
- Although metric calculations, tool execution, and evidence validation ran through the real local backend, the model turn itself used a local deterministic `FunctionModel` rather than a live OpenAI call, so token counts and latency reflect the local stream stub.
