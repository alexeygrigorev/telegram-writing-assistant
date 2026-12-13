# Assay result

Source: https://github.com/aybruhm/assay/blob/main/README.md
Source: https://github.com/aybruhm/assay/blob/main/scripts/label_evals.py

Run outcome: real local Streamlit evaluation labeler UI reading the repository's checked-in evaluation results and human labels with no API key, no external services, and no code modifications.

Run command:

```bash
uv sync --all-groups
uv run streamlit run scripts/label_evals.py \
  --server.headless true \
  --server.address 127.0.0.1 \
  --server.port 8637 \
  --browser.gatherUsageStats false
```

Inputs and fixtures:

- Checked-in evaluation results file `src/planner/resources/evals/results/results-final.jsonl` (60 scenarios) and human labels file `src/planner/resources/evals/labels.csv` (26 labeled responses: 22 good, 4 bad).
- Selected scenario `E001` ("I earn £45,000 a year and live in England. What is my take-home pay?") from the sidebar selector.

Mocks and skipped integrations:

- No mocks or code patches were needed for `scripts/label_evals.py`.
- Anthropic API, PostgreSQL checkpoint store, Arize Phoenix tracing collector, Provenance audit gateway, and live web research were not contacted.

Screenshots:

- `assay-eval-labeler.png` (1440x970) - Assay Streamlit evaluation labeler showing scenario E001 (England take-home pay on a £45,000 salary) with the validated breakdown table (£35,919.60 net pay, £6,486.00 income tax, £2,594.40 National Insurance), assumptions, citation/tool/latency/validation metrics, and sidebar labeling progress (26/60 labeled; 22 good, 4 bad).

Suggested figure alt and figcaption:

- alt: Assay Streamlit evaluation labeler displaying a validated UK take-home pay breakdown for a £45,000 England salary alongside citation, tool, latency, and validation metrics
- figcaption: Assay evaluation labeler showing a checked-in E001 take-home pay response with validated tax figures, tool and citation metrics, and human labeling progress

Limitations:

- No public deployment URL was listed in the repository README.
- The screenshot shows the documented offline Streamlit evaluation labeler (`scripts/label_evals.py`) over checked-in evaluation runs rather than a live PostgreSQL-backed CLI session against Anthropic or Provenance.
