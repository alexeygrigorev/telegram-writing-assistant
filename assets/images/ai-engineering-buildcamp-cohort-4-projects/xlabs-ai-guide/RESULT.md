# XLabs AI Guide result

Source: https://github.com/snap7979/xlabs-ai-guide-buildcamp/blob/main/README.md
Source: https://github.com/snap7979/xlabs-ai-guide-buildcamp/blob/main/app.py
Source: https://github.com/snap7979/xlabs-ai-guide-buildcamp/blob/main/agent.py

Run outcome: real local Streamlit UI backed by the repository's local minsearch Kubernetes documentation index (`data/kubernetes_troubleshooting_docs.json`), with a deterministic local Responses client replacing the OpenAI API call.

Run command:

```bash
uv sync
XLABS_LOCAL_MOCK=1 OPENAI_API_KEY=sk-local-demo uv run streamlit run app.py \
  --server.headless true \
  --server.address 127.0.0.1 \
  --server.port 8629 \
  --browser.gatherUsageStats false
```

Inputs and fixtures:

- Repository-committed Kubernetes troubleshooting knowledge base in `data/kubernetes_troubleshooting_docs.json`.
- Selected built-in scenario in `app.py`: `Service Connectivity` ("A Kubernetes Service cannot reach its Pods. Users cannot access the application through the Service.").
- Entered learner response: `I would check if the Service has endpoints using kubectl get endpoints, and verify that the Service selector matches the Pod labels.`
- Real `search_docs` and `read_doc` tool functions executed against the local minsearch index and returned `debug-services`.

Mocks and skipped integrations:

- OpenAI Responses API (`gpt-4o-mini`) was replaced in the temporary checkout's `agent.py` with a deterministic local mock client that triggers the real `search_docs` and `read_doc` tool loop and returns a 4-section assessment grounded in `debug-services`.
- Pydantic Logfire remote export was disabled (`logfire.configure(send_to_logfire=False, console=False)`).
- No public deployment URL exists for this repository.

Screenshots:

- `xlabs-ai-guide-assessment.png` (900x1035) - real Streamlit UI showing the completed assessment output for the Service Connectivity scenario: Demonstrated Understanding, Knowledge Gaps (separating demonstrated misconceptions from unmentioned checks), Suggested Next Steps with allowlisted `kubectl` commands, Relevant Documentation link (`Debugging Services`), and the expanded Technical Details - Tool Activity panel showing `search_docs` and `read_doc` arguments.

Suggested alt / figcaption:

- `alt`: XLabs AI Guide Streamlit assessment screen showing Demonstrated Understanding, Knowledge Gaps, Suggested Next Steps with kubectl commands, Relevant Documentation, and expanded search_docs and read_doc tool activity
- `figcaption`: XLabs AI Guide Streamlit assessment view running locally with the repository's Kubernetes docs index and a deterministic local model replacement, separating demonstrated understanding from unmentioned checks and displaying tool activity

Limitations:

- Assessment prose came from a deterministic local mock Responses client rather than a live `gpt-4o-mini` call, so it does not test live model grading accuracy.
- Logfire remote tracing was not exercised.
