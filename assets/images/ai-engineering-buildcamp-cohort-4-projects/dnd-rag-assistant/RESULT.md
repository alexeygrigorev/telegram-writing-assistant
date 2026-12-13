# D&D 5E Rules and Character Assistant result

Source: https://github.com/george-taschina/dnd-rag-assistant/blob/main/README.md
Source: https://github.com/george-taschina/dnd-rag-assistant/blob/main/app.py
Source: https://github.com/george-taschina/dnd-rag-assistant/blob/main/doc_agent.py

Run outcome: real local Streamlit UI backed by the repository's local minsearch index over the committed 10-book D&D 5E knowledge base, with a deterministic PydanticAI FunctionModel replacing the OpenAI model call.

Run command:

```bash
uv sync
DND_LOCAL_MOCK=1 OPENAI_API_KEY=sk-local-demo uv run streamlit run app.py \
  --server.headless true \
  --server.address 127.0.0.1 \
  --server.port 8625 \
  --browser.gatherUsageStats false
```

Inputs and fixtures:

- Committed repository knowledge base in `data/documents.json` (10 D&D 5E rulebooks and campaign PDFs, chunked and indexed locally by `tools.py`).
- Submitted question in the Streamlit chat input: `How does an opportunity attack work? What triggers it and what does it cost?`
- The real `search_rules` and `read_passage` tools ran against the local minsearch index, returning `D&D 5E - Player's Handbook.pdf` at character offset `681000`.

Mocks and skipped integrations:

- OpenAI Responses API (`openai-responses:gpt-4o-mini`) was replaced in the temporary checkout's `doc_agent.py` with a deterministic PydanticAI `FunctionModel` that invokes the real `search_rules` and `read_passage` tools and returns a grounded rules answer citing Player's Handbook, D&D 5E.
- Pydantic Logfire remote export was disabled (no `LOGFIRE_WRITE_TOKEN` set; `send_to_logfire="if-token-present"` kept spans local).
- Public Cloud Run deployment (`https://dnd-rag-assistant-295549769491.europe-west1.run.app`) returned HTTP 200 and started loading Streamlit, but was not used to avoid triggering paid model requests on the author's deployment.

Screenshots:

- `dnd-rag-assistant-chat.png` (1440x795) - real Streamlit UI showing the D&D 5E Rules Agent header, the Session usage sidebar (session id, question count, token counts, and estimated session cost), the user's opportunity attack question, the cited 4-point answer, the expanded Tools called (2) inspector displaying `search_rules` and `read_passage` calls with real Player's Handbook offset `681000`, and the thumbs-up / thumbs-down feedback controls.

Suggested alt / figcaption:

- `alt`: D&D 5E Rules Agent Streamlit interface answering an opportunity attack question with rulebook citations, expanded search_rules and read_passage tool calls, feedback buttons, and session token and cost metrics
- `figcaption`: D&D 5E Rules Agent Streamlit UI running locally against the indexed rulebooks with a deterministic local model replacement, showing cited rules output, expanded tool calls, feedback buttons, and session usage tracking

Limitations:

- The answer text came from a deterministic local `FunctionModel` in the temporary checkout rather than a live `gpt-4o-mini` completion, so it does not test live LLM response quality or latency.
- Logfire remote trace upload and live Cloud Run execution were not exercised.
