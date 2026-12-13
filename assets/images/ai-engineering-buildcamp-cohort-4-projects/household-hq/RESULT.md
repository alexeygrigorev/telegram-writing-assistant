# Household HQ result

Source: https://github.com/annushka-au/ai-buildcamp-personal-expense-intelligence-agent/blob/main/README.md
Entry point: https://github.com/annushka-au/ai-buildcamp-personal-expense-intelligence-agent/blob/main/app.py
Database schema & seed: https://github.com/annushka-au/ai-buildcamp-personal-expense-intelligence-agent/blob/main/db/schema.sql, https://github.com/annushka-au/ai-buildcamp-personal-expense-intelligence-agent/blob/main/db/seed_expenses.py

Run outcome: real local Streamlit UI backed by a local PostgreSQL + pgvector container seeded with the repository's synthetic demo dataset (`data/expenses.json` and `data/expenses_household_2.json`).

Run command:

```bash
docker run -d --name c4-2-household-hq-pg \
  -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=expense_agent \
  -p 127.0.0.1:8620:5432 pgvector/pgvector:pg16
PGPASSWORD=postgres psql -h 127.0.0.1 -p 8620 -U postgres -d expense_agent -f db/schema.sql
PGPASSWORD=postgres psql -h 127.0.0.1 -p 8620 -U postgres -d expense_agent -f db/staging.sql
uv sync
DATABASE_URL=postgresql://postgres:postgres@127.0.0.1:8620/expense_agent OPENAI_API_KEY=sk-local-demo \
  uv run python db/seed_expenses.py
DATABASE_URL=postgresql://postgres:postgres@127.0.0.1:8620/expense_agent OPENAI_API_KEY=sk-local-demo \
  uv run streamlit run app.py --server.headless true --server.address 127.0.0.1 --server.port 8617 --browser.gatherUsageStats false
```

Inputs and fixtures:

- Built-in synthetic datasets `data/expenses.json` (25 records for `household-1`) and `data/expenses_household_2.json` (15 records for `household-2`), plus monthly budgets seeded by `db/seed_expenses.py`.

Mocks and skipped integrations:

- OpenAI (`OPENAI_API_KEY`): not contacted. In the isolated `/tmp/c4-2-household-hq` checkout only, `embeddings.py` was patched so `embed_text` and `embed_texts` return deterministic SHA-256-seeded 1536-dimensional unit vectors when `OPENAI_API_KEY=sk-local-demo` so `db/seed_expenses.py` runs offline.
- Ollama (`OLLAMA_BASE_URL`): not running; the UI stayed in `DEMO` mode.
- Logfire: remote telemetry disabled (`send_to_logfire=False` when `LOGFIRE_TOKEN` is unset in `agent.py`).

Screenshots:

- `household-hq-overview.png` (1440x950) - Household HQ Streamlit Overview dashboard showing the sidebar with the `DEMO / REAL DATA` mode switch and navigation (`Overview`, `Subscriptions`, `Recurring charges`, `Anomalies`, `Transactions`, `Ask AI`, `Imports`), summary KPI cards (`$2,652.43` total spend, 25 transactions, top category `Household`), and the `Spend by category` pie chart and breakdown table computed from PostgreSQL.

Suggested figure text:

- `alt`: `Household HQ Overview dashboard showing the Demo/Real Data switch, spending KPI cards, and category breakdown chart`
- `figcaption`: `Household HQ Overview dashboard showing the Demo/Real Data switch, spending KPI cards, and category breakdown computed from the seeded local PostgreSQL database`

Limitations:

- No public deployment URL exists in the repository; the app was run locally.
- Embeddings for `db/seed_expenses.py` were generated deterministically offline rather than via OpenAI `text-embedding-3-small`.
- Live LLM chat queries (`Ask AI`), Ollama real-data mode, and SMTP email notifications were not exercised.
