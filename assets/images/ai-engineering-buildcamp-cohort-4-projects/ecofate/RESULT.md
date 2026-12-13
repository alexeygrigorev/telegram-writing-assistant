# EcoFate result

Source: https://github.com/jodhernandezbe/EcoFate/blob/main/README.md
Source: https://github.com/jodhernandezbe/EcoFate/blob/main/frontend/README.md
Source: https://github.com/jodhernandezbe/EcoFate/blob/main/frontend/src/App.tsx
Source: https://github.com/jodhernandezbe/EcoFate/blob/main/config/settings.toml

Run outcome: real local React and Vite frontend (`frontend/`) driven by a local deterministic fixture API matching EcoFate's `/api/v1/*` contract. The public deployment at https://ecofate.org returned HTTP 200 with a sign-in gate ("Sign in to your EcoFate account"), so no account was created and the local frontend was captured instead.

Run command:

```bash
git clone --depth 1 https://github.com/jodhernandezbe/EcoFate.git /tmp/c4-5-ecofate
npm --prefix /tmp/c4-5-ecofate/frontend ci --legacy-peer-deps
/usr/bin/python3 /tmp/c4-5-ecofate-fixture-api.py &
API_URL=http://127.0.0.1:8653 npm --prefix /tmp/c4-5-ecofate/frontend run dev -- --host 127.0.0.1 --port 8654
```

Inputs and fixtures:

- Local deterministic Benzene (CAS 71-43-2) screening assessment fixture served from `/tmp/c4-5-ecofate-fixture-api.py` on `127.0.0.1:8653`, matching EcoFate's `ClientConfig`, `UserInfo`, and `ThreadSnapshot` TypeScript schemas (`frontend/src/types/api.ts`).
- Two synthetic Harris County, TX facilities (Pasadena Terminal and Bayport Refining Complex) with 3 km receptor buffers, schematic downwind wedges, EPA IRIS inhalation benchmarks, community hazard quotient and lifetime cancer risk extrema, worker exposure screening values, and an assistant summary message.

Mocks and skipped integrations:

- OpenAI (`gpt-4.1-mini`), PostgreSQL, Redis, Celery workers, EPA CompTox, EPA Envirofacts TRI/NEI, US Census API, Open-Meteo, and Logfire were not contacted.
- All `/api/v1/*` endpoints (`/auth/me`, `/settings/client`, `/settings/keys`, `/usage/quota`, `/chat/current-thread`) were served by the local deterministic fixture HTTP server.
- MapLibre GL loaded the configured CARTO Positron vector basemap tiles for the Houston/Pasadena/Deer Park region.

Screenshots:

- `ecofate-workspace.png` (1680x980) - real EcoFate split-screen workspace showing the left navigation rail, the Overview summary cards (community Hazard Quotient 1.42 High / 0.31 Moderate, Lifetime cancer risk 3.3 x 10^-4 High / 7.2 x 10^-5 Moderate, and Worker Exposure 8-hr TWA / occupational limit and hazard quotient), the MapLibre facility map with two markers, 3 km circular buffers, schematic downwind wedges, and risk legend, and the right-hand Assistant panel with the Benzene screening summary and token/cost header.

Suggested figure text:

- alt: EcoFate split-screen workspace showing benzene screening risk cards, a MapLibre facility map with 3 km buffers and downwind sectors near Houston, and the copilot assessment summary
- figcaption: EcoFate split-screen workspace showing community and worker risk cards, a facility map with 3 km buffers and schematic downwind wedges, and the copilot summary (real React frontend backed by a local benzene screening fixture; https://ecofate.org requires account sign-in)

Limitations:

- The public deployment at https://ecofate.org requires account sign-in and a user-supplied OpenAI API key, so it was not used.
- The workspace numbers, facility records, and assistant summary come from a local deterministic fixture rather than a live LangGraph agent run against EPA TRI, CompTox, Census, and OpenAI.
