# AI Credit Monitoring result

Source: https://github.com/brunopiresr/capstone-ai-private-credit/blob/main/README.md
Source: https://github.com/brunopiresr/capstone-ai-private-credit/blob/main/src/credit_monitoring/web_v2/app.py
Source: https://github.com/brunopiresr/capstone-ai-private-credit/blob/main/docs/worked-example.md

Run outcome: real local Streamlit Web V2 UI running bundled deterministic covenant calculations and a deterministic local `FunctionModel` fixture for the multi-agent credit review.

Run command:

```bash
uv sync --extra ml --frozen
uv run --frozen --extra ml streamlit run src/credit_monitoring/web_v2/app.py \
  --server.headless true \
  --server.address 127.0.0.1 \
  --server.port 8601 \
  --client.toolbarMode minimal \
  --browser.gatherUsageStats false
```

Inputs and fixtures:

- No public deployment URL is documented in the repository or article, so the app was run locally on `127.0.0.1:8601`.
- Used the checked-in synthetic financial dataset (`data/app/synthetic/synthetic_quarterly_financials.csv` and `data/app/synthetic/synthetic_covenant_terms.csv`) and bundled logistic-regression model (`data/models/logistic_regression`) for the documented worked-example borrower `Northstar Packaging (SYN002)` as of `2025-09-30` (net leverage `5.19x` against the `<= 5.50x` contract threshold, `0.31x` headroom).
- Pre-populated the temporary checkout's SQLite workflow database (`data/runtime/portfolio/`) by running the real `BorrowerWorkflow.assess` pipeline across Q1 - Q3 2025 and the real `CreditReviewService.review_assessment` pipeline with PydanticAI `FunctionModel` (`ScriptedModel` from `tests/model_helpers.py`).

Mocks and skipped integrations:

- OpenAI (`OPENAI_API_KEY`) was not contacted; the multi-agent bullish, bearish, and coordinator review stages ran against local deterministic `FunctionModel` callbacks (`function:local-fixture-bullish`, `function:local-fixture-bearish`, `function:local-fixture-coordinator`).
- SEC EDGAR live downloads (`SEC_USER_AGENT`) were not contacted.
- Logfire cloud telemetry export (`LOGFIRE_TOKEN`) was not contacted.

Screenshots:

- `credit-monitor-syn002-review.png` (`1500x1492`) - Credit Analyst view in Web V2 for `Northstar Packaging (SYN002)` at `2025-09-30`, showing the `AI Offline (No API Key)` badge, deterministic `Covenant Compliance & Headroom` table (`Net Leverage`, `COMPLIANT`, `5.19x`, `<= 5.50x`, `0.31x`), and `AI Credit Review Results` (`Recommendation`, `Bullish`, and `Bearish` tabs) synthesizing the bullish and bearish perspectives from a local fixture review.

Suggested caption:

```html
<figure>
  <img src="../../assets/images/ai-engineering-buildcamp-cohort-4-projects/ai-credit-monitoring/credit-monitor-syn002-review.png" alt="AI Credit Monitoring Web V2 analyst workspace showing covenant compliance headroom for borrower SYN002 alongside a multi-agent bullish and bearish review synthesis">
  <figcaption>AI Credit Monitoring's analyst workspace displaying deterministic net-leverage headroom for synthetic borrower SYN002 alongside a local fixture synthesis of the bullish and bearish review agents.</figcaption>
</figure>
```

Limitations:

- The covenant math and headroom figures are real deterministic calculations over the repository's synthetic borrower bundle, while the `AI Credit Review Results` text was supplied by a deterministic local `FunctionModel` fixture rather than a live OpenAI call.
