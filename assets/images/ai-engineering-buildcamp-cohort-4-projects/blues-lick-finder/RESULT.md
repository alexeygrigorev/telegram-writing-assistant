# Blues Lick Finder result

Source: https://github.com/MuddyWires/blues-lick-finder/blob/main/README.md
Source: https://github.com/MuddyWires/blues-lick-finder/blob/main/Makefile
Source: https://github.com/MuddyWires/blues-lick-finder/blob/main/streamlit_app/app.py
Source: https://github.com/MuddyWires/blues-lick-finder/blob/main/lick_finder/agent/present.py

Run outcome: real local Streamlit chat UI executing catalog search (`minsearch`), ID verification, and catalog metadata hydration over the bundled 36-lesson sample dataset with a deterministic local `FunctionModel`.

Run command:

```bash
uv sync --group app --frozen
LICK_DATA_DIR=/tmp/c4-1-blues-lick-finder/sample_data \
  uv run --frozen python -m lick_finder.integrations.catalog_import
LICK_LOCAL_DEMO=1 LICK_DATA_DIR=/tmp/c4-1-blues-lick-finder/sample_data \
  uv run --frozen --group app streamlit run streamlit_app/app.py \
  --server.headless true \
  --server.address 127.0.0.1 \
  --server.port 8605 \
  --client.toolbarMode minimal \
  --browser.gatherUsageStats false
```

Inputs and fixtures:

- No public deployment URL is documented in the repository or article, so the app was run locally on `127.0.0.1:8605`.
- Imported the repository's checked-in sample catalog (`data/sample/lessons.json` and `data/sample/levels.json`, 36 blues lessons) into an isolated temporary SQLite database (`/tmp/c4-1-blues-lick-finder/sample_data/lick_finder.db`) via `lick_finder.integrations.catalog_import`.
- Submitted the chat query `Find well-taught lessons for Hide Away by Freddie King`.

Mocks and skipped integrations:

- OpenAI chat and query-embedding calls (`OPENAI_API_KEY`) were not contacted. In the temporary `/tmp` checkout only, query retrieval used the repository's built-in `tfidf` (`minsearch`) path (`lick_finder/integrations/search.py`) and agent orchestration used a deterministic PydanticAI `FunctionModel` (`function:local-fixture`) that called `search_lessons` and returned catalog `video_id` picks hydrated and verified by `LessonStore.hydrate()`.
- YouTube / `yt-dlp` / `youtube-transcript-api` were not contacted.
- Logfire cloud export and 30-day query client (`LOGFIRE_TOKEN`, `LOGFIRE_READ_TOKEN`) were not contacted.

Screenshots:

- `blues-lick-finder-hide-away.png` (`1320x1115`) - Streamlit chat interface showing session cost tracking (`Model: function:local-fixture`), the query for Freddie King's `Hide Away`, three catalog-verified lesson recommendations (`JustinGuitar Songs`, `TomoFujitaMusic`, and `Marty Music`) hydrated with level, duration, and YouTube links, the expanded `Details` tool-call trace (`search_lessons({'query': 'Hide Away Freddie King'})`), and thumbs-up/down feedback controls.

Suggested caption:

```html
<figure>
  <img src="../../assets/images/ai-engineering-buildcamp-cohort-4-projects/blues-lick-finder/blues-lick-finder-hide-away.png" alt="Blues Lick Finder Streamlit chat ranking three catalog-verified Freddie King Hide Away guitar lessons with tool-call details and session telemetry">
  <figcaption>Blues Lick Finder ranking three catalog-verified Freddie King Hide Away lessons from its bundled sample dataset, with hydrated metadata, tool-call trace details, and feedback controls (local fixture model).</figcaption>
</figure>
```

Limitations:

- Per the repository README, the bundled 36-lesson sample dataset uses short transcript summaries and includes no chapter timestamps, so each lesson displays `No sections listed for this lesson.`
- Ranking text came from a deterministic local `FunctionModel` fixture rather than a live `gpt-5.4-mini` call, while `search_lessons`, ID verification, and metadata hydration ran the real application code.
