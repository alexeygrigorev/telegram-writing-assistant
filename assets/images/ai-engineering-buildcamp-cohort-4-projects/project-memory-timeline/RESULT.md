# Project Memory Timeline result

Source: https://github.com/xaarrie/aishippinglabs-project-xabiarrieta/blob/main/installation/containers.md

Run outcome: real local .NET 10 Web API, React ClientApp, and PostgreSQL 17 (`pgvector`) stack running via Docker Compose with `PROJECT_TIMELINE_DEMO=true` and two synthetic timeline entries created through the UI.

Run command:

```bash
python3 scripts/containers/update_context.py
find dotnet -name "*.proto" | sed 's/^/!/' >> .dockerignore
docker compose --env-file /tmp/c4-6-pmt.env -p c46pmt up --build --wait --wait-timeout 240 app
```

Inputs and fixtures:

- `PROJECT_TIMELINE_DEMO=true` seeded the `SYNTHETIC-DEMO` project and `MAIN` timeline on startup.
- Logged in as the bootstrap administrator (`x.arrieta@ibernova.com`) and created two synthetic timeline entries via the `New entry` UI form: `"Kickoff architecture decision"` and `"Scope update: review workflow"`.

Mocks and skipped integrations:

- OpenAI (`OPENAI_API_KEY`) was not configured and no live model calls or background fact extraction (`TimelineFacts__ProcessingEnabled="false"`) were executed.
- In the temporary `/tmp/c4-6-project-memory-timeline` checkout only, `scripts/containers/update_context.py` was run and the 8 `.proto` files under `dotnet/src/ProjectTimeline.Telemetry/` and `dotnet/src/ProjectTimeline.UI.WebApi/` were appended to `.dockerignore` so the Docker SDK build could compile `ProjectTimeline.Telemetry`.

Screenshots:

- `project-memory-timeline-workspace.png` (`1440x1032`) - Authenticated React workspace for `SYNTHETIC-DEMO: Synthetic demonstration` showing the navigation sidebar (`Projects`, `Project conversation`, `Profile`, `Users`), the `MAIN: Timeline` section with `New entry` and two `Draft` timeline entries (`Kickoff architecture decision` and `Scope update: review workflow`), and the `Search accepted facts` panel on the right.

Suggested figure metadata:

- `alt`: `Project Memory Timeline React workspace showing the SYNTHETIC-DEMO project, MAIN timeline entries, and the Search accepted facts panel`
- `figcaption`: `Project Memory Timeline running locally via Docker Compose (.NET 10, React, PostgreSQL 17 with pgvector), showing the SYNTHETIC-DEMO workspace with two draft timeline entries and the Search accepted facts panel.`

Limitations:

- Fact extraction and `Search accepted facts` were not invoked because `OPENAI_API_KEY` was omitted and `TimelineFacts__ProcessingEnabled` is `"false"` in `compose.yaml`.
