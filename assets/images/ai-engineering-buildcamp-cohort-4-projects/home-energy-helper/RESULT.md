# Home Energy Helper result

Source: https://github.com/nracharla2002/ai-buildcamp-capstone/blob/main/README.md
Source: https://github.com/nracharla2002/ai-buildcamp-capstone/blob/main/app.py
Source: https://github.com/nracharla2002/ai-buildcamp-capstone/blob/main/home_energy_agent/agent.py

Run outcome: real local Streamlit UI, real deterministic bill comparison calculation (`compare_monthly_bills`), and real Energy.gov local minsearch retrieval over the repository's checked-in cache (`data/energygov_cache.json`), with a deterministic local `FunctionModel` replacing the OpenAI API call using a checked-in evaluation response.

Run command:

```bash
uv sync
HOME_ENERGY_LOCAL_DEMO=1 OPENAI_API_KEY=sk-local-demo \
uv run streamlit run app.py \
  --server.headless true \
  --server.address 127.0.0.1 \
  --server.port 8645 \
  --browser.gatherUsageStats false
```

Inputs and fixtures:

- Submitted the prompt "The electric bill's gone up: January was 520 kWh and $104 in 31 days, February was 650 kWh and $130 in 28 days. What can I check?" in the Streamlit question box.
- Used the repository's checked-in Energy.gov chunk cache `data/energygov_cache.json` for `search_energy_guidance`.
- Replayed the Energy.gov-cited response and token usage from entry 17 of the repository's checked-in `evals/results.json`.

Mocks and skipped integrations:

- Patched `home_energy_agent/rag.py` in the isolated temporary checkout to extend `CACHE_MAX_AGE` so the checked-in `data/energygov_cache.json` is reused offline without fetching Energy.gov pages or PDFs.
- Patched `home_energy_agent/agent.py` in the isolated temporary checkout to add a `HOME_ENERGY_LOCAL_DEMO=1` branch using PydanticAI's `FunctionModel` that invokes the real `compare_monthly_bills` tool and returns the checked-in evaluation response without calling OpenAI.
- OpenAI API, live Energy.gov HTTP/PDF fetches, and remote Logfire export (no `LOGFIRE_TOKEN` set) were not contacted.

Screenshots:

- `home-energy-helper-bill-comparison.png` (1440x1600) - Home Energy Helper Streamlit UI showing the deterministic January vs February bill comparison (+130 kWh / +25%, $+26.00 / +25%, daily average increase from 16.77 to 23.21 kWh/day, and the note that the comparison shows what changed without identifying the cause), the Energy.gov-cited guidance response linking to the Consumer Guide to Air Sealing the Home PDF, expanded Interaction details (tools called: `search_energy_guidance, compare_monthly_bills`, trace/session ID, token counts, and estimated cost), and thumbs-up/down feedback buttons.

Suggested figure alt and figcaption:

- alt: Home Energy Helper Streamlit interface showing a January to February electricity bill comparison, Energy.gov-cited guidance, tool activity, token usage, estimated cost, and feedback controls
- figcaption: Home Energy Helper local Streamlit UI comparing two electricity billing periods (+130 kWh, +$26.00) with Energy.gov-grounded checks, tool activity, and cost tracking using a local fixture model

Limitations:

- No public deployment URL was listed in the repository README.
- The guidance prose came from the repository's checked-in evaluation record (`evals/results.json`) via a local `FunctionModel` rather than a live OpenAI inference call.
- Because the prompt contains two dollar signs (`$104` and `$130`), Streamlit's Markdown renderer styles the text between them as inline math in the user message bubble; this is the unmodified behavior of `app.py`.
