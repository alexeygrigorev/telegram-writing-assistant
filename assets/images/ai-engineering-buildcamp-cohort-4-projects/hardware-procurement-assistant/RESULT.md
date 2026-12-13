# Hardware Procurement Assistant result

Source: https://github.com/BulandMalik/ai-buildcamp-capstone-project1/blob/main/README.md
Source: https://github.com/BulandMalik/ai-buildcamp-capstone-project1/blob/main/docs/how-to-run-and-read.md
Source: https://github.com/BulandMalik/ai-buildcamp-capstone-project1/blob/main/docs/kb/samples/make_sample_datasheet.py
Source: https://github.com/BulandMalik/ai-buildcamp-capstone-project1/blob/main/backend/src/procurement_app/bootstrap/main.py
Source: https://github.com/BulandMalik/ai-buildcamp-capstone-project1/blob/main/frontend/src/App.tsx

Run outcome: real local React + Vite frontend and FastAPI backend running the repository's ingestion, retrieval, citation-gate, PDF viewer bounding-box highlight, and `PdfiumRenderer` Diagram Mode crop pipeline over a synthetic oscillator datasheet fixture.

Run command:

```bash
cd backend && uv sync --frozen
cd ../frontend && npm ci --no-audit --no-fund && npm run build
cd ../backend && PYTHONPATH=/tmp/c4-1-hardware-procurement-assistant \
  uv run --frozen uvicorn demo_api:create_demo_app --factory \
  --host 127.0.0.1 --port 8609
```

Inputs and fixtures:

- No public deployment URL is documented in the repository or article, so the app was run locally on `127.0.0.1:8609`.
- Built a one-page synthetic CMOS oscillator datasheet PDF (`EXAMPLE-OSC100-datasheet.pdf`, part `OSC100` `Rev. 1.0`) modeled directly on `docs/kb/samples/make_sample_datasheet.py` and `backend/tests/pdfs.py`, containing `Table 1. Electrical Characteristics` (`VDD` `3.13 V` min, `3.30 V` typ, `3.47 V` max; `tSU` `5.0 ms` max) and `Figure 1. 10-Pin QFN Package Pinout (Top View)` (`Pin 10 VDD`, `Pin 6 CLK`, `Pin 1 OE`, `Pins 4 and 5 GND`).
- Ingested the PDF through the real `UploadDocument` and `ProcessNextJob` use cases (`PdfiumInspector`, `LocalBlobStore`, chunking, and citation verification).

Mocks and skipped integrations:

- Azure OpenAI, OpenAI, and Ollama model endpoints were not contacted; `WorkflowAssistant` and `AskAboutRegion` ran against deterministic local chat, scope, embedder, and vision fakes from `backend/tests/fakes.py` while keeping the real `SearchPassages`, citation gate (`finalize_answer`), `PdfiumRenderer` region cropper, SSE streaming (`/api/chat`), and React UI.
- PostgreSQL / `pgvector` and the child-process Docling PyTorch parser were replaced at the repository port boundary with the project's own contract-verified in-memory adapters from `backend/tests/fakes.py` (`FakeDocumentRepository`, `FakeElementRepository`, `FakeChunkRepository`, `FakeVectorIndex`, `FakeKeywordIndex`, `FakeJobQueue`, `FakeParser`).
- Langfuse observability (`compose.observability.yml`) was not contacted.

Screenshots:

- `procurement-cited-datasheet.png` (`1600x956`, primary recommendation) - Three-pane workspace showing `OSC100` marked `ready` and selected in `Documents`, a cited answer (`FROM YOUR DATASHEETS`) with clickable `[2] OSC100 · p.1` and `[3] OSC100 · p.1` chips in `Ask your datasheets`, and the right-hand `PDF viewer` open to `Page 1 of 1` with the golden bounding-box highlight over `Table 1. Electrical Characteristics`.
- `procurement-diagram-mode.png` (`1600x956`, optional alternate) - Same workspace with `Diagram mode` toggled on, `Figure 1. 10-Pin QFN Package Pinout` selected on page 1, and the `Figure on page 1` card rendering the `PdfiumRenderer` region crop alongside the deterministic vision answer.

Suggested caption:

```html
<figure>
  <img src="../../assets/images/ai-engineering-buildcamp-cohort-4-projects/hardware-procurement-assistant/procurement-cited-datasheet.png" alt="Hardware Procurement Assistant three-pane workspace showing a selected oscillator datasheet, a cited specification answer, and the PDF viewer highlighting Table 1 Electrical Characteristics">
  <figcaption>Hardware Procurement Assistant answering an electrical specification query over a synthetic oscillator datasheet and highlighting the cited Electrical Characteristics table on the rendered PDF page (local fixture models).</figcaption>
</figure>
```

Limitations:

- The datasheet PDF (`EXAMPLE-OSC100`) is a synthetic fixture built with the repository's stdlib PDF generator rather than a vendor-copyrighted PDF, and model/storage adapters used `backend/tests/fakes.py` in-memory implementations rather than live Azure OpenAI, Docling OCR, or PostgreSQL containers.
