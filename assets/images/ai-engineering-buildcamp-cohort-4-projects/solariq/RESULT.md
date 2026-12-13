# SolarIQ result

Source: https://github.com/ksingh225/solariq-agent/blob/feature/week1-rag/README.md
Source: https://github.com/ksingh225/solariq-agent/blob/feature/week1-rag/week3-agent/frontend/src/App.jsx
Source: https://github.com/ksingh225/solariq-agent/blob/feature/week1-rag/week3-agent/app/schemas.py
Source: https://github.com/ksingh225/solariq-agent/blob/feature/week1-rag/week2-realtime-data/app/solar_analytics.py

Run outcome: real local React and Vite frontend (`week3-agent/frontend/`) driven by a local deterministic fixture API that runs the repository's real `estimate_solar_generation` calculation and cites checked-in `data/raw/solar_knowledge.txt` passages.

Run command:

```bash
git clone --depth 1 --branch feature/week1-rag https://github.com/ksingh225/solariq-agent.git /tmp/c4-5-solariq
npm --prefix /tmp/c4-5-solariq/week3-agent/frontend ci
/usr/bin/python3 /tmp/c4-5-solariq-fixture-api.py &
npm --prefix /tmp/c4-5-solariq/week3-agent/frontend run dev -- --host 127.0.0.1 --port 8658
```

Inputs and fixtures:

- Built-in suggestion card clicked in the UI: "Why is my solar plant generating less power today?"
- Real deterministic calculation from `week2-realtime-data/app/solar_analytics.py` (`estimate_solar_generation(capacity_kw=100.0, irradiance_wm2=420.0, efficiency=0.80)` -> `33.6 kW`).
- Real knowledge passages read from checked-in `data/raw/solar_knowledge.txt` (cloud cover impact on irradiance and PV performance factors).

Mocks and skipped integrations:

- OpenAI, Open-Meteo weather API, Sentence Transformers embedding download, and Qdrant vector store were not contacted.
- `week3-agent/frontend/vite.config.js` in the temporary `/tmp/c4-5-solariq` clone was pointed at `http://127.0.0.1:8657`, where `/tmp/c4-5-solariq-fixture-api.py` returned a `SolarAssessment`-compliant JSON response for `POST /chat`.

Screenshots:

- `solariq-assessment.png` (1440x1605) - real SolarIQ React UI showing the sidebar, the submitted performance question, and the structured SolarIQ Assessment card with Summary (33.6 kW deterministic estimate at 420 W/m^2), Evidence (separating estimated and documented sources), Root cause hypotheses, Recommendations with risk levels and human-approval requirements (low/medium/high), Limitations, and the operational verification notice.

Suggested figure text:

- alt: SolarIQ React assistant interface displaying a structured solar plant underperformance assessment with separated estimated and documented evidence, root cause hypotheses, risk-tiered recommendations, and limitations
- figcaption: SolarIQ React assistant interface displaying a structured solar performance assessment with separated evidence types, root cause hypotheses, risk-tiered recommendations with human-approval flags, and limitations (real frontend with local deterministic calculation and repository knowledge fixture)

Limitations:

- The assessment structure was assembled by a local fixture API rather than a live PydanticAI OpenAI call, live Qdrant semantic search, or live Open-Meteo weather lookup.
- No actual plant SCADA or inverter telemetry was connected.
