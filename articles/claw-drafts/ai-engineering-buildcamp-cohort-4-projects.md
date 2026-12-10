# 21 AI Projects from AI Engineering Buildcamp Cohort 4

The fourth cohort of my AI Engineering Buildcamp wrapped up this week, and 21 participants finished with a capstone project.

The projects cover a wide range of real problems. They include a private credit monitor, a blues guitar lesson finder, a hardware datasheet assistant, and a local-first expense tracker. Other participants built a D&D rules helper, a chemical exposure screener, and an audio word-muting engine.

This isn't the first post about the projects that AI Engineering Buildcamp graduates built.

I wrote about the previous cohorts earlier:

- First cohort: [5 ideas for AI agents](https://aishippingblog.com/p/5-ideas-for-ai-agents-and-openais)
- Second cohort: [9 Real-Life AI Projects from AI Engineering Buildcamp Graduates](https://aishippingblog.com/p/9-real-life-ai-projects-from-ai-engineering)
- Third cohort: [13 AI Projects from AI Engineering Buildcamp Cohort 3](https://aishippingblog.com/p/13-ai-projects-from-ai-engineering)

Six participants presented their projects live on [Demo Day](https://www.youtube.com/watch?v=wD71JsG_VfA), so we'll start with them.

## AI Credit Monitoring

Bruno Ramos is a solution architect at Arcesium who took the course to get back into development. He built [AI Credit Monitoring](https://github.com/brunopiresr/capstone-ai-private-credit) to help private-credit analysts check loan covenants and monitor borrower risk.

Analysts normally piece together loan agreements, amendments, and financial statements manually to spot covenant breaches. Bruno ingested 69 public SEC HTML filings, stripped the markup to Markdown, and extracted covenant limits with an LLM. Since private borrower financials aren't public, he paired those real agreements with synthetic financial inputs.

The system separates deterministic math from AI judgment:

- Agent tools run deterministic covenant calculations and headroom checks against the extracted loan terms.
- Two review agents then analyze the borrower from opposing angles, one bullish and one bearish, and a coordinator agent produces the final recommendation.
- Every argument records its source document, and an analyst can ask follow-up questions in chat.

The app runs on Streamlit with Logfire tracing and Docker support. Bruno also built a 60-case baseline and a 50-case evaluation set to measure diagnostic checks and judge agreement.

## Blues Lick Finder

Vlad M is an engineering manager in Madrid and a blues guitarist. He built [Blues Lick Finder](https://github.com/MuddyWires/blues-lick-finder) to find well-taught blues guitar lessons on YouTube instead of sorting by views.

You ask in plain language for something like the Hide Away intro by Freddie King or easy BB King licks. The agent searches transcripts of 750 lessons and ranks them on teaching quality (clear breakdown, slow demo, and tab detail). It also keeps a practice log so you can ask what to practice next.

The agent has seven tools covering search, saved lessons, practice history, and a topic queue. Python code verifies every returned lesson ID against the catalog instead of letting the model output links directly. It then fills in the title, channel, level, and URL from the data.

During evaluation, Vlad started with a smaller model that called the wrong tools and answered off-topic questions like Madrid weather. Switching to `gpt-5.4-mini` and refining the prompt fixed those failures, and the agent passed 63 of 65 tool-use scenarios. The stack uses PydanticAI, OpenAI embeddings, Streamlit, and Logfire.

## Hardware Procurement Assistant

Buland Malik is a software architect who built [Hardware Procurement Assistant](https://github.com/BulandMalik/ai-buildcamp-capstone-project1) for engineers working with dense electronics datasheets. Component datasheets mix text, tables, and complex technical diagrams across dozens or hundreds of pages.

Buland split his system into two stages:

- Deterministic ingestion uses Docling with OCR to parse uploaded PDFs, chunk them, embed them, and store them in Postgres with pgvector.
- The chat agent answers questions with clickable citations that jump straight to the matching page and highlight the exact source section.

During the live demo, Buland also showed Diagram Mode. You draw a rectangle around a figure or table inside the PDF, and a vision model answers questions about that specific region.

The app is Dockerized with a Next.js and React frontend, a FastAPI backend, and Langfuse for observability. It defaults to Azure OpenAI and includes an Ollama compose setup for offline use on confidential datasheets.

## Recipe Keeper

Padma Priya Garnepudi is a lead software engineer who wanted to solve a daily family problem. She saved recipe screenshots across Instagram and Pinterest, forgot where they were, and still had to figure out dinner every week.

Her [Recipe Keeper](https://github.com/priyagarnepudi/recipe-keeper) turns grouped screenshots into a searchable recipe library and weekly meal planner:

- You upload up to 12 screenshots per recipe, and a PydanticAI agent extracts the ingredients, fractions, units, and steps for review before saving to SQLite.
- You can search saved recipes by what's already in your pantry or plan a Monday-to-Sunday menu with the family.
- Exact Python calculations and unit conversions build the grocery list while excluding pantry staples and basic spices.

The app uses five PydanticAI agents, four read-only planning tools, Streamlit, and Logfire. Priya added evaluations for extraction, recipe search, and meal planning. Those checks caught subtle bugs like sugar in the ingredient list turning into stevia in the instructions.

## Household HQ

Anna Anufriyva built [Household HQ](https://github.com/annushka-au/ai-buildcamp-personal-expense-intelligence-agent) to make sense of raw bank-statement CSVs without sending personal financial data to a cloud API.

Bank exports jam merchant names, locations, and reference numbers into cryptic strings with no categories. Anna made privacy a code-level rule rather than a prompt instruction. Real household statements run entirely on local Ollama models (`Qwen3` and `nomic-embed-text`), while synthetic demo data lives in a separate table and can use a cloud model.

The app provides a dashboard alongside a chat agent. The dashboard covers spending overview, subscriptions, recurring charges, and anomalies. Both views call the same four deterministic Postgres tools so they never disagree on a number. Anna avoided text-to-SQL so the model couldn't bypass household filters.

She uses RAG in two places. Hybrid full-text and pgvector search answers open-ended questions like why December was expensive, and lookup checks how the household previously categorized the same merchant. The repository includes 96 tests against a real Postgres database, 52 labeled evaluation scenarios, Logfire traces, and both Streamlit and React interfaces.

## GrigoTel AI Assistant

Nima Dadkhah is a data engineer who built [GrigoTel AI Assistant](https://github.com/nima-dx/grigotel-ai-assistant), a shopping and support agent for a fictional phone company called GrigoTel. Its four phones are named Alexy G26, Alexy G26 Lite, Alexy G26 Pro, and Alexy G26 Fold.

The assistant combines two data sources:

- Seven PDF documents (spec sheets, a user manual, a company profile, and a privacy policy) indexed with minsearch.
- A DuckDB database holding product details, prices, colors, and live stock counts.

When a customer asks whether a phone has wireless charging or how to fix overheating, the agent searches the PDFs and cites the manual. When they ask to buy two blue G26 Pro phones, it checks DuckDB stock, calculates the total, and places the order only after explicit confirmation.

Nima built the app with Streamlit, `gpt-4o-mini`, and Logfire. Running 20 human-labeled evaluation questions with an LLM judge exposed hallucinations and repeated tool-call loops, which he fixed through prompt rules and loop guards.

The other 15 submissions weren't presented live. Here they are.

## D&D 5E Rules and Character Assistant

George Cosmin Taschina built [D&D 5E Rules and Character Assistant](https://github.com/george-taschina/dnd-rag-assistant) to answer Dungeons & Dragons 5th Edition combat, spellcasting, and character-building questions mid-session.

The app indexes 10 rulebooks and campaign documents (about 8.6 MB of text across more than 5,000 pages) using overlapping 3,000-character chunks in minsearch. When searching, it merges adjacent chunks from the same book so rules tables stay intact.

The PydanticAI agent uses four tools (`search_rules`, `read_passage`, `list_sources`, and `save_note`) and saves custom table rules across sessions. George evaluated five chunking and boosting configurations on 30 retrieval queries. He also created 50 manual agent scenarios and connected Logfire trace replay to his eval pipeline. The app is live on [Google Cloud Run](https://dnd-rag-assistant-295549769491.europe-west1.run.app).

## XLabs AI Guide

Faiz Othman built [XLabs AI Guide](https://github.com/snap7979/xlabs-ai-guide-buildcamp), a Kubernetes troubleshooting learning assistant. Instead of giving a generic checklist or a score, it evaluates the diagnostic reasoning a learner writes. It separates demonstrated understanding from misconceptions and unmentioned checks.

The agent runs on the OpenAI Responses API with minsearch over local Kubernetes docs. It exposes three tools (`search_docs`, `read_doc`, and `get_scenario`). The stack includes Streamlit, Logfire monitoring, and Docker Compose.

Faiz built 51 scenarios and reviewed 25 responses manually. After revising the judge prompt, agreement with his labels moved from 88% (22 of 25) to 96% (24 of 25). The revised judge also caught a fabricated-sources failure case.

## Audio Angel

Micah Johnson built [Audio Angel](https://github.com/micah-sircularity/audio-angel-capstone/tree/main/agent) to solve binary "explicit" labels in music and podcasts. Instead of skipping an entire song, the listener writes their own rules and the system mutes only the matching words.

You pick an Audius track or podcast episode and define what you want muted:

- Optional Spleeter vocal separation on Modal splits out the vocals so only the offending words go silent while the beat keeps playing.
- Deepgram produces word-level timestamps.
- A PydanticAI agent (Fireworks GLM 5.3 Flash) uses three tools and a 129-entry slang lexicon (hit@1 of 0.88) to flag words in context, then ffmpeg renders a muted MP3 next to the original.

The Streamlit app includes 15 labeled ground-truth tracks, an LLM judge plus deterministic recall and F1 metrics, Logfire monitoring, and a user feedback loop. Micah also documented the build in two posts: [Building the Audio Angel engine](https://thetexashacker.com/blog/building-the-audio-angel-engine/) and [Agentic accessibility](https://thetexashacker.com/blog/agentic-accessibility/).

## Assay

Abraham built [Assay](https://github.com/aybruhm/assay), a conversational financial planning assistant for users in the United Kingdom and Nigeria. It answers questions about take-home pay, pension contributions, salary versus dividends, and student loan repayments.

Because general LLMs invent numbers and mix up tax years, Assay puts all tax thresholds in versioned YAML rule packs that cite official sources. Deterministic calculators run every calculation in fixed-scale integers with no floating-point math. A validator checks every displayed figure against tool results and rejects advice language.

The durable LangGraph agent uses PostgreSQL checkpoints, interrupts when facts are missing, and logs traces to Phoenix. The repository includes 370 tests and a 60-scenario evaluation set that reached 60 passes after fixing real tool bugs. Its third LLM judge revision agreed with all 26 human-labeled responses.

## Safe Change Agent

Mahmoud Chebbani works on a large AWS serverless insurance system. Figuring out how EventBridge rules, SQS queues, DynamoDB tables, and CDK stacks connect can take days. He built [Safe Change Agent](https://github.com/mahmoudchebbani/safe-change-agent) to help engineers map an unfamiliar serverless codebase before changing it.

The agent uses four read-only tools (`list_files`, `search_code`, `read_file`, and `search_docs`) and cites `file:line` locations. It rejects questions built on false premises like non-existent Kafka topics or services. It runs locally against OpenAI or Amazon Bedrock and is deployed on Amazon Bedrock AgentCore Runtime with Claude Haiku 4.5.

Mahmoud created 55 evaluation scenarios across happy paths, edge cases, false premises, and off-topic prompts. The project includes Logfire cost tracking, a CLI, and a Streamlit UI. When earlier LLM judges missed incomplete answers because they couldn't see the repo, he gave his v3 judge the same read-only tools to check completeness.

## Home Energy Helper

Narender Racharla built [Home Energy Helper](https://github.com/nracharla2002/ai-buildcamp-capstone) to help households compare electricity bills across billing periods. It also gives energy-saving guidance grounded in U.S. Department of Energy sources.

You enter kWh usage, bill totals, and optional billing days for two periods. Deterministic Python tools calculate usage and cost differences, percentage changes, and daily averages. A PydanticAI agent retrieves cited passages from cached Energy.gov pages and PDFs.

The assistant is explicit that bill totals show what changed without proving why, and it asks for missing inputs instead of guessing. The Streamlit app displays tool activity, token usage, estimated cost, and thumbs-up/down feedback. It's backed by Logfire tracing and a human-labeled evaluation alignment pipeline.

## Enterprise Security Knowledge and Ticket Resolution Agent

Binayok Bhowmik built [Enterprise Security Knowledge and Ticket Resolution Agent](https://github.com/binayokbhowmikxp/security-knowledge-ticket-agent/tree/feature/streamlit-ui), a read-only Privileged Access Management (PAM) assistant. It helps investigate Linux and Windows account onboarding, password rotation, and connector failures.

A PydanticAI agent running `gpt-4o-mini` selects among three read-only tools over synthetic PAM data. That dataset contains 25 knowledge articles, 12 assets, and 15 historical tickets indexed with minsearch. The Streamlit UI displays tool activity, source IDs, citation warnings, and Logfire trace IDs.

Binayok wrote 219 offline tests, ran 50 live-model investigations, and reviewed 20 responses manually. Across two structured judge versions, agreement with his human labels improved from 55% to 70%.

## EcoFate

Jose Hernández built [EcoFate](https://github.com/jodhernandezbe/EcoFate) to turn fragmented environmental data into screening-level chemical exposure risk profiles. It's live at [ecofate.org](https://ecofate.org), where you can sign up with your own OpenAI key and run an assessment.

Public health researchers and risk assessors normally pull industrial release records, toxicity benchmarks, weather, and population data from separate databases. EcoFate uses a LangGraph agent with 12 tools to gather EPA TRI releases, chemical properties, stack parameters, and census figures. It then runs deterministic dispersion equations to estimate community and worker exposure.

The app returns an overview, a facility map, and a downloadable report with every value sourced. It also pauses to ask when a required input is missing. The stack runs on FastAPI, Redis with Celery workers, PostgreSQL, and Docker.

## SolarIQ

Kalavati Singh built [SolarIQ](https://github.com/ksingh225/solariq-agent/tree/feature/week1-rag), a solar energy intelligence proof of concept structured as incremental milestones from RAG to agentic decision support.

The core retrieval pipeline uses PyMuPDF to extract text from solar photovoltaic PDFs into paragraph-aware chunks. It embeds those chunks with Sentence Transformers (`all-MiniLM-L6-v2`) and stores them in a local Qdrant vector database behind a FastAPI service. Later folders in the repository add real-time solar data integration, an agent with tools and safety controls, evaluation scenarios, and production checks.

## Rule-Aware Data Analyst

Aicha Rezzoug built [Rule-Aware Data Analyst](https://github.com/REZZOUGAICHA/rule-aware-analyst) to fix common problems in text-to-SQL chatbots. Plain SQL bots invent metric formulas, bypass permissions, and guess why a number moved.

Her core rule is that the language model never produces facts:

- Metrics live in `config/metrics.yaml`, and the planner LLM picks a metric name rather than writing raw SQL.
- Code checks the user's role and access policy before compiling any SQL.
- Code computes driver analysis (mix and rate splits) and renders a chart plus a "how this was computed" panel.

The project uses PydanticAI, Groq, Streamlit, and Logfire. Aicha evaluated 58 scenarios across 11 categories, pushing judge v2 to 0.91 accuracy on dev and 0.95 on test. She also added a CI quality gate that fails builds if data leaks or scores drop below baseline.

## Project Memory Timeline

Xabi Arrieta built [Project Memory Timeline](https://github.com/xaarrie/aishippinglabs-project-xabiarrieta) to help teams track what's known about a project and where each claim came from. It also tracks how facts changed when newer updates corrected older ones.

Unlike most submissions in Python, Xabi implemented the main application in .NET using the Microsoft Agent Framework with a React frontend and PostgreSQL. The system stores original timeline entries, extracts source-grounded facts with provenance, and supports explicit review and corrections. It retrieves still-valid facts with citations and coverage warnings.

The Dockerized repository includes seven judge suites, dedicated evaluation comparison UIs for human versus model scores, Logfire telemetry, and a retrospective on autonomous coding.

## Food Security Agent

Harun Abdulqadir built [Food Security Agent](https://github.com/26th247/food-security-agent), a report-grounded research assistant for humanitarian analysts explaining changes in food insecurity in Somalia.

Instead of reading through situation reports manually, an analyst asks a question about a region and season. A PydanticAI agent searches eight official reports from IPC, FSNAU, and WFP using three tools (`list_reports`, `search_reports` and `get_report`). Answers cite report titles and publication dates while separating causal claims from co-occurrence.

Harun ran a 24-question retrieval benchmark to choose 3,000-character chunks with 1,500-character overlap in minsearch. He also built a 27-scenario evaluation suite with Streamlit labeling, Logfire trace replay, and an LLM judge (78% accuracy against human labels).

## Industrial Reporting Agent

Xavier Pascual built [Industrial Reporting Agent](https://github.com/a0010dev/ai-capstone-lab), a read-only industrial quality assistant. Quality staff can compare periods, look at manufacturing orders, and explain defect contributions without waiting on IT.

Python handles every metric calculation, while a PydanticAI agent (`gpt-4o-mini`) selects among four typed async tools and cites supporting documents. The Streamlit app displays defect breakdowns, source metadata, token usage, and estimated cost alongside Logfire traces.

Xavier evaluated 50 scenarios (54 turns) with human labels and recorded 81.1% judge agreement (43 of 53). He also committed verification scripts so reviewers can check saved metrics without an API key.

## NGO Impact Reporting Assistant

Shally Subhash built [NGO Impact Reporting Assistant](https://github.com/shallysubhash/impact-analysis-assistant), a local Streamlit tool for NGO staff. It turns Kannada WhatsApp activity updates into searchable records and Karnataka impact-framework summaries.

Staff import authorized exports, read original and translated messages, check ten impact-framework rows, and download a PDF report with village meeting counts. An optional read-only OpenAI SDK agent (`gpt-4.1-mini`) uses three tools (`search_reports`, `lookup_indicators`, and `meeting_counts`) capped at three tool rounds and instrumented with Logfire.

On 14 human-approved synthetic evaluation cases, updating the count tool and instructions lifted the pass rate from 64.3% to 92.9% on judge v1. A stricter citation-checking judge v2 scored 57.1% and surfaced remaining citation issues.

## Kubernetes Runbook Copilot

Sultan Musaev built [Kubernetes Runbook Copilot](https://github.com/sulimusa/k8s-runbook-copilot) to investigate what changed right before a Kubernetes outage.

A dedicated collector watches Kubernetes resources and keeps 30 days of sanitized before-and-after changes. When an incident happens, the investigation agent combines that retained history, current cluster state, and runbooks to return a cited timeline and next checks. Production mode stays read-only, while an isolated dev lab supports one reviewed Service-selector restoration.

The app ships with three recorded investigations you can browse in Streamlit without a cluster or API key, plus Docker, Helm charts, and CI. Sultan also ran a 24-case knowledge study comparing history-only versus history-plus-RAG answers and built a 36-scenario incident suite.

## Wrapping up

At the end of Cohort 3, I wrote that my main priority for Cohort 4 was helping more participants finish with a completed project. Going from 13 projects in Cohort 3 to 21 in Cohort 4 is a real step forward. The engineering bar across testing, evaluation, and observability also keeps rising.

If any of these projects gives you an idea for your own, here's [how to write a good README](https://aishippingblog.com/p/how-to-write-a-good-readme) so other people can try it.

If you want to build a system like these, check out [AI Engineering Buildcamp](https://maven.com/alexey-grigorev/from-rag-to-agents). Use code "SUBSTACK" to get 20% off.
