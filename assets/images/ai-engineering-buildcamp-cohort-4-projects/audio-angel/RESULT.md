# Audio Angel result

Source: https://github.com/micah-sircularity/audio-angel-capstone/blob/main/agent/README.md
Source: https://github.com/micah-sircularity/audio-angel-capstone/blob/main/agent/app/streamlit_app.py
Source: https://github.com/micah-sircularity/audio-angel-capstone/blob/main/agent/app/pages/listen.py
Source: https://github.com/micah-sircularity/audio-angel-capstone/blob/main/agent/evals/data/ground_truth/aud_4356bzr.json

Run outcome: real local Streamlit UI (Listen page) backed by a committed ground-truth track and transcript fixture (`evals/data/ground_truth/aud_4356bzr.json`), the real mute-interval planner (`flags_to_intervals`), and local run logging (`runs.jsonl`), with external audio/transcription/LLM calls replaced deterministically in the temporary checkout.

Run command:

```bash
cd agent
uv sync
AUDIO_ANGEL_LOCAL_MOCK=1 \
AUDIO_ANGEL_DATA_DIR=/tmp/c4-3-audio-angel-data \
FIREWORKS_API_KEY=sk-local-demo \
DEEPGRAM_API_KEY=dg-local-demo \
VOCAL_SEPARATION=off \
PYTHONPATH=src \
uv run streamlit run app/streamlit_app.py \
  --server.headless true \
  --server.address 127.0.0.1 \
  --server.port 8633 \
  --browser.gatherUsageStats false
```

Inputs and fixtures:

- Committed ground-truth track fixture `evals/data/ground_truth/aud_4356bzr.json` (`BPM Ft. The BloodFunks - Grixxly`, 32 transcript lines, 5 labeled flags across `profanity` and `violence`).
- Selected rule checkboxes in the Listen UI: Profanity, Slurs, and Graphic violence.
- Clicked Find what to mute to run the pipeline and populate section 4 (Review flags) and the annotated transcript.

Mocks and skipped integrations:

- Audius API search (`app/components.py`) was replaced in the temporary checkout with the committed `aud:4356bzr` track metadata.
- Audio download, Modal Spleeter vocal separation, and Deepgram nova-3 transcription (`pipeline.prepare` in `src/audio_angel/pipeline/orchestrator.py`) were replaced with the committed `Transcript` from `aud_4356bzr.json`.
- Fireworks GLM 5.3 Flash flagging agent and embeddings (`pipeline.analyze`) were replaced with deterministic `LineFlag` objects built from the track's committed ground-truth expected flags, filtered by the selected rules, while still running the real `flags_to_intervals` planner and `log_run`.
- Pydantic Logfire remote export was disabled (no `LOGFIRE_TOKEN` set).
- ffmpeg audio rendering (step 5) was not triggered because no downloaded MP3 was fetched.
- No public deployment URL exists for this repository.

Screenshots:

- `audio-angel-review-flags.png` (1440x925) - real Streamlit Listen UI showing the sidebar navigation (Listen, Label, Monitor), section 4 (Review flags) with run summary metrics, the interactive flag review table (`include`, `verdict` thumbs-up/down selector, `time`, `line`, `muted words`, `rule`, `confidence`), the 32-line transcript with muted-line markers, Report a missed word expander, and Save feedback button.

Suggested alt / figcaption:

- `alt`: Audio Angel Streamlit Listen interface showing the Review flags table with include toggles, thumbs-up verdict selectors, muted words, profanity and violence rules, confidence scores, and the annotated 32-line transcript
- `figcaption`: Audio Angel Streamlit Listen page running locally with a committed ground-truth track fixture and deterministic flag results, showing the interactive flag review table, annotated transcript, and feedback controls

Limitations:

- Flags and transcript came from the repository's committed ground-truth JSON fixture rather than live Audius download, Deepgram transcription, Modal Spleeter separation, or Fireworks LLM inference.
- A/B muted MP3 playback rendering via ffmpeg was not exercised.
