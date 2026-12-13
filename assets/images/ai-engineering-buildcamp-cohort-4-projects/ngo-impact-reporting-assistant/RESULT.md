# NGO Impact Reporting Assistant result

Source: https://github.com/shallysubhash/impact-analysis-assistant/blob/main/README.md
Source: https://github.com/shallysubhash/impact-analysis-assistant/blob/main/impact_framework/dashboard.py
Source: https://github.com/shallysubhash/impact-analysis-assistant/blob/main/data/synthetic_reports.json

Run outcome: real unmodified local Streamlit UI using the bundled synthetic demo reports, local Karnataka impact-framework summary, and local PDF report generator without any mocks or API keys.

Run command:

```bash
uv sync --frozen
uv run --frozen python -m streamlit run impact_framework/dashboard.py \
  --server.headless true \
  --server.address 127.0.0.1 \
  --server.port 8677 \
  --browser.gatherUsageStats false
```

Inputs and fixtures:

- Checked-in synthetic dashboard sample `data/synthetic_reports.json` selected via the `Synthetic demo reports` radio option in `impact_framework/dashboard.py`, followed by clicking `Generate report`.

Mocks and skipped integrations:

- No application code was patched or mocked.
- Google Drive OAuth import, Google Cloud Translation, OpenAI API (`gpt-4.1-mini` optional assistant), and Logfire remote export were not invoked.

Screenshots:

- `ngo-impact-reporting-assistant-report.png` (1520x1595) - Streamlit dashboard showing the generated ten-row Karnataka impact-framework summary (`KA-P04-R06` through `KA-P04-R11`), local `Download report (PDF)` button, supporting activity table, original Kannada WhatsApp text alongside its English translation, and provisional indicator match diagnostics (`needs_clarification`).

Suggested figure caption:

- alt / figcaption: `NGO Impact Reporting Assistant in Streamlit showing the generated ten-row Karnataka impact-framework summary, PDF download button, original Kannada activity message alongside its English translation, and indicator verification notes from synthetic demo reports`

Limitations:

- No public cloud deployment exists (`README.md` specifies local execution only).
- The screenshot demonstrates the offline synthetic report, translation-pair inspection, framework mapping, and local PDF workflow; it does not exercise live Google Drive ingestion, Google Cloud Translation, or the optional OpenAI Q&A box.
