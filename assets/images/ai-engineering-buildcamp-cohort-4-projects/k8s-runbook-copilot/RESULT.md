# Kubernetes Runbook Copilot result

Source: https://github.com/sulimusa/k8s-runbook-copilot/blob/main/README.md
Source: https://github.com/sulimusa/k8s-runbook-copilot/blob/main/app/ui.py
Source: https://github.com/sulimusa/k8s-runbook-copilot/blob/main/docs/history-demo-results.json

Run outcome: real unmodified local Streamlit UI browsing the repository's recorded historical investigations (`History only` versus `History + RAG`) without a Kubernetes cluster, mocks, or API keys.

Run command:

```bash
uv sync --frozen --all-extras
uv run --frozen --all-extras streamlit run app/ui.py \
  --server.headless true \
  --server.address 127.0.0.1 \
  --server.port 8681 \
  --browser.gatherUsageStats false
```

Inputs and fixtures:

- Built-in `Recorded investigations` mode (`Rollout and OOM: service knowledge...`, synthetic snapshot `2026-11-20T12:00:00+00:00`) backed by checked-in saved runs in `docs/history-demo-results.json` and developer adjudications in `docs/history-demo-adjudications.json`.

Mocks and skipped integrations:

- No application code was patched or mocked.
- Live Kubernetes LIST/WATCH collector, dev Service-selector repair, OpenAI API calls, and external OTLP/Grafana stack were not invoked.

Screenshots:

- `k8s-runbook-copilot-investigation.png` (1680x1925) - Streamlit `Cluster History Copilot` view showing the `Investigation scope` sidebar (`Recorded investigations` selected with operational knowledge retrieval enabled) and the expanded side-by-side `History only` versus `History + RAG` investigation comparison for the `cache-api:v2` rollout OOM incident, including cited timeline observations (`[H1]`, `[H2]`), retrieved worker/cache budget context, missing evidence, next checks, and mitigation verification steps.

Suggested figure caption:

- alt / figcaption: `Kubernetes Runbook Copilot in Streamlit comparing History only and History + RAG investigations for a recorded post-rollout OOM scenario, with cited timeline events, service cache-budget context, and next verification checks`

Limitations:

- No public cloud deployment is claimed by the repository.
- The screenshot renders one of the three committed recorded development runs on a synthetic cluster snapshot rather than a live Kubernetes cluster or a fresh LLM call.
