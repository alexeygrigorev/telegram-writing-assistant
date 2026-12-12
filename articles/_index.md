# Articles Index

This file tracks the article collections in this repository. Articles are organized into the most specific matching subfolder.

## Template for New Articles

When adding a new article, include this frontmatter and opening:

    ---
    title: "Article Title"
    created: YYYY-MM-DD
    updated: YYYY-MM-DD
    tags: [tag1, tag2, tag3]
    status: draft|published
    ---

    # Article Title

    Brief description of what this article is about.

Keep the Description column to one short sentence - what the article is about, not an inventory of everything inside it.

## Special Documents

Repository-wide indexes and long-running collections with special underscore-prefixed filenames.

| Title | Status | Last Updated | Description |
|-------|--------|--------------|-------------|
| [Interesting Resources](_interesting-resources.md) | draft | 2026-11-13 | Curated collection of tools, resources, and project ideas for the newsletter |
| [Substack Archive Index](_substack-archive-index.md) | draft | 2026-11-27 | Lookup table of all published Substack posts (title, description, URL), used to insert direct links to things Alexey has already shared |
| [Weekly Log](_weekly-log.md) | draft | 2026-07-09 | Running log of what was done each week. Topics with their own dedicated article appear as short summaries with links; smaller items stay inline |

## Metadata

Reference documents used by the writing system rather than article drafts.

| Title | Status | Last Updated | Description |
|-------|--------|--------------|-------------|
| [Substack Writing Style](_meta/substack-writing-style.md) | draft | 2026-08-22 | How the Substack posts are written, distilled from the complete archive of 47 published posts |

## AI Shipping Labs

Community strategy, platform notes, member research, plans, workshops, and courses.

| Title | Status | Last Updated | Description |
|-------|--------|--------------|-------------|
| [AI Shipping Labs Marketing and Content Strategy](ai-shipping-labs/marketing-and-content.md) | draft | 2026-10-04 | Marketing channels, funnel, lead magnets, pricing, moat, and content strategy for the community. |
| [AI Engineering Buildcamp Cohort 4 Launch](ai-shipping-labs/content/ai-engineering-buildcamp-cohort-4-launch.md) | draft | 2026-10-01 | Photo from the cohort 4 launch call. |
| [AI Shipping Labs Course Ideas](ai-shipping-labs/content/courses.md) | draft | 2026-10-16 | Course and workshop ideas for the community, with the member requests behind them. |
| [AI-Assisted Automation Course Idea](ai-shipping-labs/content/ai-assisted-automation-course-idea.md) | draft | 2026-09-03 | Concept for a paid course on AI-assisted automation |
| [AI Shipping Labs Content Plan](ai-shipping-labs/ai-shipping-labs-content-plan.md) | draft | 2026-08-03 | Gap analysis of the current workshop catalog, a repackaging of the existing sessions into six courses, and the next eight workshops to run |
| [Mini-Course Proposal: LLM Wikis as Agent Memory](ai-shipping-labs/content/llm-wikis-agent-memory-mini-course.md) | draft | 2026-07-31 | Vendor-neutral 90-minute mini-course with theory, a reusable wiki skill, two demos, fit boundaries and a two-part publishing plan |
| [AI Shipping Labs Website Feedback (2026-07-13)](ai-shipping-labs/ai-shipping-labs-feedback-2026-07-13.md) | draft | 2026-07-13 | Team member feedback on the AI Shipping Labs website: main page vs Community Overview split, sprint landing pages, free-sample section, Activities page navigation, and the Workshops section |
| [Course Idea: Safely Running Agents Around Production](ai-shipping-labs/content/agent-production-safety-course.md) | draft | 2026-07-03 | Small course on setting up production alongside agents safely - sandbox account and isolated machine, temporary sandbox-only access, moving work to prod via CI/CD with OIDC, and how to do the projects |
| [Community Session Ideas](ai-shipping-labs/content/community-session-ideas.md) | draft | 2026-07-03 | Session ideas from community members: memory layer for AI agents, documenting agent learnings, refactoring AI slop, mock interviews and resume reviews, interview-prep topics, book-reading sprints, system design with an AI interviewer, pitch practice, mastermind format |
| [Workshop and Course Ideas from Member Plans](ai-shipping-labs/workshop-and-course-ideas-from-member-plans.md) | draft | 2026-06-25 | Member-data-grounded synthesis of AI Shipping Labs blockers, 10 workshop ideas, and 3 five-day mini-course ideas mapped to personas |
| [Workshop Ideas: Agent Durability and Caching Internals](ai-shipping-labs/content/agent-durability-caching-workshops.md) | draft | 2026-06-17 | Two interview-driven workshop ideas: agent durability/idempotency/resumption (LangGraph, Pydantic AI) and caching internals (KV cache) |
| [AI Shipping Labs Community Activities](ai-shipping-labs/activities.md) | draft | 2026-05-21 | Community activities, accountability formats, mentoring, office hours, and sprint calls. |
| [Community Observations](ai-shipping-labs/community-observations.md) | draft | 2026-04-24 | Cross-member patterns: perfectionism / needing to understand everything, no clear picture of the role, idea for a Lightning Lesson on the depth of skills needed |
| [User Interviews](ai-shipping-labs/user-interviews.md) | draft | 2026-04-20 | Overview of the AI Shipping Labs member interview effort and its findings. |
| [Community Platform Feature Ideas](ai-shipping-labs/platform-ideas.md) | draft | 2026-04-07 | Feature ideas and product notes for the AI Shipping Labs platform. |
| [AI Shipping Labs - Target Personas](ai-shipping-labs/personas.md) | draft | 2026-03-21 | Target personas used to understand and support AI Shipping Labs members. |
| [Python Primer Course Idea](ai-shipping-labs/content/python-primer-course-idea.md) | draft | 2026-03-05 | Paid Python prerequisite course for AI Engineering and Zoomcamps - "Python for AI Engineering" with podcast aggregator project |
| [Multi-Agent Patterns for the Course](ai-shipping-labs/content/multi-agent-patterns-course.md) | draft | 2026-02-22 | Multi-agent patterns for the AI Buildcamp course module: evaluation, subagent, planner-executor, orchestration |
| [Testing Workshop Idea](ai-shipping-labs/content/testing-workshop-idea.md) | draft | - | Workshop idea covering practical software testing foundations. |
| [AI Shipping Labs User Interviews](ai-shipping-labs/interviews/_index.md) | draft | - | Index of individual AI Shipping Labs member interviews and persona assignments. |
| [AI Shipping Labs Personalized Plans](~/git/zoom-calls/1x1/plans/_index.md) | draft | - | Index of personalized learning and sprint plans for AI Shipping Labs members. |

## DataTalks.Club

DataTalks.Club platform, event, publishing, and product-planning material.

| Title | Status | Last Updated | Description |
|-------|--------|--------------|-------------|
| [DataTalks.Club Migration to the New Website](datatalksclub/dtc-new-site-migration.md) | draft | 2026-12-09 | Comprehensive migration log: consolidating Jekyll/CMP/Academy/Luma/Mailchimp onto a single Django app on Contabo, two-phase cutover, post-launch incidents, and lessons learned, plus the Dec 8-9 performance work (per-request logging, standby reads, caches, CloudFront, Contabo hidden CPU steal, release churn from agent sessions) |
| [DataTalks.Club Unified Platform](datatalksclub/datatalks-club-unified-platform.md) | draft | 2026-08-11 | Planning document for consolidating DataTalks.Club's fragmented surfaces (course repos, docs, FAQ, course management platform) into one unified portal - problem statement, vision, how to approach the redesign, and a map of the current org |
| [Playbooks and Agents for DataTalks.Club Events and Content](datatalksclub/datatalks-club-playbooks-and-agents.md) | draft | 2026-07-20 | Ideas for extending the course promotion playbooks to events and other recurring activities, handing post creation to agents, and replacing the podcast guest back-and-forth with a form |
| [Product Shipping Zoomcamp](datatalksclub/product-shipping-zoomcamp.md) | draft | 2026-10-16 | Concept for an end-to-end product development Zoomcamp - six modules plus midterm and capstone, taking students from idea to a deployed, measured, publicly launched, peer-reviewed product, with build-in-public starting from Module 1 |
| [Publishing Zoomcamp Lessons in Text Form](datatalksclub/zoomcamp-text-course-publishing.md) | draft | 2026-04-30 | Idea to publish each LLM Zoomcamp / DataTalks.Club lesson as a long written conspectus with diagrams (Paul Iusztin's Substack format), to own destination traffic, show page-level stats, and attract more sponsors |

## Marketing

General marketing, distribution, social-content, SEO, and search-visibility material.

| Title | Status | Last Updated | Description |
|-------|--------|--------------|-------------|
| [Building Backlinks for DataTalks.Club](marketing/datatalks-club-backlinks.md) | draft | 2026-11-26 | Backlink building tasks for DataTalks.Club course listings, speaker profiles, and resource pages across external platforms. |
| [Course Promotion Through Podcast Guests](marketing/course-promotion-through-podcast-guests.md) | draft | 2026-10-01 | Plan to invite course-topic practitioners to the podcast and register listeners through Maven. |
| [Social Post Ideas](marketing/social-post-ideas.md) | draft | 2026-03-12 | Curated social media content ideas and inspiration |
| [Ranking for AI Search: LinkedIn Visibility and AI Overview Tracking](marketing/ai-search-visibility.md) | draft | 2026-03-10 | LinkedIn AI visibility study findings and AI Overview Tracker concept for monitoring brand presence in AI search |

## Raw Articles

Draft articles and talk material whose core substance has already been collected.

| Title | Status | Last Updated | Description |
|-------|--------|--------------|-------------|
| [GitHub Actions Minutes Ran Out, So We're Putting Runners on a Contabo VPS](raw-articles/github-actions-minutes-self-hosted-runners.md) | draft | 2026-12-09 | GitHub Actions minutes hit 100%, DataTalksClub CI stopped, and a Contabo VPS was bought for free self-hosted runners instead of paying GitHub. |
| [Slack Moderation: How the Current System Works](raw-articles/slack-moderation-current-setup.md) | draft | 2026-12-03 | How the DataTalks.Club Slack moderation bot works: five-stage pipeline, deterministic rules plus LLM decider, ban candidate identification, test case management |
| [Roles in an AI Team](raw-articles/roles-in-ai-team.md) | draft | 2026-09-03 | Updated version of the Data Team Roles article with the AI Engineer role added |
| [Interview Experiment](raw-articles/interview-experiment.md) | draft | 2026-08-11 | Running log of the experiment of interviewing at different companies, starting with the first interview at Deriv |
| [Diagram Creator: Declarative SVG and PNG Workflows](raw-articles/diagram-generator.md) | complete | 2026-08-09 | How the deterministic diagram creator turns JSON specifications into editable SVG and PNG diagrams. |
| [Stylint: Enforcing My Writing Style on AI Assistants](raw-articles/stylint.md) | draft | 2026-05-19 | Python linter (github.com/alexeygrigorev/stylint) that codifies writing-style rules as code instead of long markdown style guides, so agents stop skipping them |
| [DataTalks.Club Platform Idea](raw-articles/data-talks-club-platform.md) | draft | 2026-04-27 | Custom DataTalks.Club site with on-site events, registration, summary emails, and course management. Revisit ~September for ML Zoomcamp |
| [Configuring Claude Code](raw-articles/configuring-claude-code.md) | draft | 2026-04-05 | Configuration, aliases, slash commands, skills, safety hooks, disabling bypass permissions, and token usage reduction |
| [Benchmarking SQLiteSearch](raw-articles/benchmarking-sqlitesearch.md) | draft | 2026-02-26 | Benchmarking SQLiteSearch with Simple Wikipedia and vector search benchmarks from Milvus/Zilliz, HNSW and IVF implementations, v0.0.3 release |
| [Testing AI Agents with the Judge Pattern](raw-articles/testing-agents-with-judge-pattern.md) | draft | 2026-02-25 | Using agents to evaluate other agents |
| [Course Material Preparation](raw-articles/course-material-preparation.md) | draft | 2026-02-25 | Workflow for keeping code and documentation in sync |
| [AI Engineer Role Survey](raw-articles/ai-engineer-role-survey.md) | draft | 2026-02-22 | Survey collecting first-hand accounts from AI Engineer practitioners about their roles, tools, and interview experiences |
| [Hetzner Server Setup](raw-articles/hetzner-server-setup.md) | draft | 2026-02-21 | Setting up a dedicated Hetzner server for running bots, AI workloads, and development environments |
| [AI Engineer RPG Game](raw-articles/ai-engineer-rpg-game.md) | draft | 2026-02-13 | RPG game for interview practice built with OpenCode/GLM-5 in Rust |
| [AI as Personal Analyst](raw-articles/ai-as-personal-analyst.md) | draft | 2026-02-12 | Talk about using AI for Excel automation, data cleaning, and scaling document review |
| [Streaming JSON Parsing with jaxn](raw-articles/jaxn-streaming-json.md) | draft | 2026-01-29 | Streaming parser for LLM structured output |
| [Course Management Agent](raw-articles/course-management-agent.md) | draft | 2026-01-23 | Automating course administration tasks with Claude Skills |

## Ideas

Recorded content, project, and workflow ideas for later development.

| Title | Status | Last Updated | Description |
|-------|--------|--------------|-------------|
| [Product Shipping Course (January 2027)](ideas/content/product-shipping-course.md) | draft | 2026-12-11 | Idea collection page for a course on shipping products, focused on the operational side: promotion, niche selection, Reddit analysis, content plans. |
| [Product Shipping Course Video Notes](ideas/content/product-shipping-course-notes/_index.md) | draft | 2026-12-11 | Detailed notes from reference videos and books for the product shipping course. |
| [Case Study Factory](ideas/content/case-study-factory.md) | draft | 2026-12-03 | The case study factory concept applied to online courses, sponsors, and community building |
| [SaaS Zero to Ten Million: Adam Robinson's Complete Playbook](ideas/content/saas-zero-to-ten-million-course.md) | draft | 2026-11-29 | Detailed structured notes from Adam Robinson's YouTube course on bootstrapping SaaS from zero to $10M ARR. |
| [Million Dollar Weekend - Book Notes](ideas/million-dollar-weekend-book-notes.md) | draft | 2026-10-01 | Notes on committing to 100 repetitions, making repetition easy, and choosing a marketing goal. |
| [ChatGPT for Kleinanzeigen Listings](ideas/content/chatgpt-kleinanzeigen-listings.md) | draft | 2026-10-01 | A friend asks ChatGPT to create second-hand listings from photos and choose prices. |
| [Personal Scheduler Deployment](ideas/projects/personal-scheduler-deployment.md) | draft | 2026-10-01 | Agent deployment report covering shared authentication and TLS certificate fixes. |
| [Coming Up with Project Ideas](ideas/coming-up-with-project-ideas.md) | draft | 2026-09-17 | How to pick portfolio projects: three project types, cap-the-time rule, a portfolio-workflow flowchart, Buildcamp demo-day examples, and Alexey's own pet-project write-ups |
| [Indie Game Promotion Strategy](ideas/indie-game-promotion.md) | draft | 2026-09-17 | Notes from a Berlin data breakfast on promoting indie games via social accounts, demo platforms, and Steam wishlisting |
| [Start Small Stay Small - Book Notes](ideas/start-small-stay-small-book-notes.md) | draft | 2026-09-09 | Book notes on goal-setting, the three roles (technician, manager, entrepreneur), product priority ordering, and tour pages |
| [Opik Customer Story: Evaluating and Improving the DataTalks.Club FAQ Assistant](ideas/content/faq-assistant-opik-customer-story.md) | draft | 2026-07-31 | Proposal and future Substack placeholder for adding Opik traces, test suites and prompt optimization to the production FAQ assistant |
| [Project Approach Reference Doc](ideas/project-approach-reference-doc.md) | draft | 2026-04-22 | Reusable doc for "take my project to production" requests from AI Shipping Labs members - pick one project, describe current + target state, ship end-to-end, metrics from business goals |
| [Personal Project Ideas](ideas/projects/personal-project-ideas.md) | draft | 2026-03-02 | Personal project ideas to implement: voice-based document editing, notebook server for Claude Code, voice-controlled dev bot, DataTasks, content reuse system |
| [Pet Projects](ideas/projects/pet-projects.md) | draft | 2026-02-28 | Karpathy's advice on becoming an expert through depth-first projects, teaching, and self-comparison |
| [AI Agent Project Ideas](ideas/projects/agent-project-ideas.md) | draft | 2026-02-26 | Collection of AI agent project ideas for AI Buildcamp students: GitHub issue bot, idea generator, job analytics, knowledge management, journaling |

## Work in Progress

Articles currently being developed from a researched outline.

| Title | Status | Last Updated | Description |
|-------|--------|--------------|-------------|
| [How I Automated My Business with a Mini PC and AI Agents](work-in-progress/business-automation-setup.md) | draft | 2026-10-16 | Physical and software setup for automating business tasks with a ThinkCentre mini PC, Grok Bot, and VPN-routed AI agents. |
| [Cloudflare Git for Agents Competition](work-in-progress/cloudflare-git-for-agents-competition.md) | draft | 2026-10-16 | Daily log of participating in Cloudflare's competition to build a git alternative for agentic workloads. |
| [Organizational Agents - Progress Report](work-in-progress/organizational-agents-progress-report.md) | draft | 2026-10-08 | Experiment with multi-team AI agent organization: hierarchy, self-healing, and the gap between design and operational reliability. |

## Testimonials

Testimonial collections grouped by program.

| Title | Status | Last Updated | Description |
|-------|--------|--------------|-------------|
| [AI Engineering Buildcamp Testimonials](testimonials/ai-buildcamp-testimonials.md) | draft | 2026-06-19 | Collected testimonials from AI Engineering Buildcamp participants |
| [AI Dev Tools Zoomcamp Testimonials](testimonials/ai-dev-tools-zoomcamp-testimonials.md) | draft | 2026-05-02 | Testimonials from AI Dev Tools Zoomcamp participants: Carina Ye on finding the course while job-hunting and going on to ship her first iOS app (Prana: Breathwork Meditation) |
| [Data Engineering Zoomcamp Testimonials](testimonials/data-engineering-zoomcamp-testimonials.md) | draft | 2026-04-30 | Collected DE Zoomcamp testimonials in one place: anonymous "new neural pathways" thank-you, Freeman Onah on the clear course structure, Evgeniia on Spark/Flink/Kestra modules and the overall experience |
| [Services Website Testimonials](testimonials/services-testimonials.md) | draft | 2026-02-15 | Collection of testimonials for the services website |

## Claw Drafts

Articles drafted by Clo from topic research and voice templates.

| Title | Status | Last Updated | Description |
|-------|--------|--------------|-------------|
| [Prompt Engineering Is Dead. Long Live Context Engineering.](claw-drafts/context-engineering.md) | draft | 2026-07-24 | Strategic Essay + Framework (~2,000 words). Prompt engineering evolved into context engineering with 1M-token windows. Four-layer framework: Selection, Ordering, Compression, Eviction |
| [Too Many Tools: What the MCP Backlash Gets Right, and What It Misses](claw-drafts/mcp-vs-code.md) | draft | 2026-08-15 | Strategic Essay + Framework (~2,100 words). MCP tool-count limits + code-first backlash + 5-rule hybrid framework + OpenClaw case study |
| [Context Engineering in Production: What Survives Long Sessions](claw-drafts/context-engineering-in-production.md) | draft | 2026-08-15 | Practical Workflow (~2,300 words). Context rot, compaction, external memory, sub-agent isolation, 5-stage production stack + OpenClaw memory case study |
| [Durable Agents: Stop Losing Step 37 of 40](claw-drafts/durable-agents.md) | draft | 2026-08-18 | Practical Workflow + Concepts hybrid (~2,250 words). Durable execution for agents: journal/replay mechanics, LLM non-determinism, engine landscape, Durability Ladder framework |
| [DeepSeek Harness Went Viral. Here's How It Works](claw-drafts/deepseek-harness.md) | draft | 2026-08-22 | Tool Teardown (~2,560 words). Rewritten primary-source teardown of dsh: vendored Cordis kernel, two Mermaid diagrams, enforced log invariant, guards and sandbox, postmortems, generated tool catalog, cited comparison with Claude Code / Codex CLI / opencode |
| [Everyone Runs Agents Now. 41% of Them Break Every Day.](claw-drafts/state-of-agents-2026.md) | draft | 2026-08-28 | Data essay (~1,800 words). Temporal survey: adoption vs reliability gap, cross-checked, four-metric dashboard |
| [The SaaSpocalypse Is Real. So Is the Maintenance Bill.](claw-drafts/saaspocalypse.md) | draft | 2026-08-28 | Strategic Essay (~1,650 words). Rebuild wave vs maintenance bill, three-gate Rebuild Filter |
| [Context That Improves Itself](claw-drafts/self-improving-context.md) | draft | 2026-08-28 | Concepts Explainer (~1,800 words). ACE, Meta-Harness, memory wave, self-improvement ladder |
| [The Open-Source AI CEO: A Joke That Ships](claw-drafts/open-executive.md) | draft | 2026-08-28 | Tool Teardown lite (~1,500 words). OpenExecutive teardown + delegation ladder |
| [The Skeptic Scorecard: Dan Luu Audited Ed Zitron, and It Wasn't Close](claw-drafts/ai-skeptic-scorecard.md) | draft | 2026-09-03 | Reaction essay (~1,900 words). Zitron prediction audit + how to scorecard AI sources |
| [AI Migrated My Apps from AWS to Bare Metal and Now I Pay 70% Less](raw-articles/aws-to-contabo-coolify.md) | draft | 2026-10-22 | Build Log. AWS cost dig (sandbox orphan KMS keys, main account $483.14 Oct 1-21) to 2x Contabo VPS + Coolify (EUR 70.44/mo): Relay-first cutover, ALBs/RDS/public IPv4 gone, observability, post-cutover incidents, costs through Nov 26 ($17.25/day to $3.78 + $2.60 Contabo; Relay Monday SES sends separate). Publishing notes in `aws-to-contabo-coolify-meta.md` |
| [Making a Better Git](claw-drafts/making-a-better-git.md) | draft | 2026-11-12 | Build Log (~2,550 words). Cloudflare Git competition entry built by a team of coding agents, the problems along the way, the demo and the result |
| [21 AI Projects from AI Engineering Buildcamp Cohort 4](claw-drafts/ai-engineering-buildcamp-cohort-4-projects.md) | draft | 2026-12-10 | Project showcase (~2,000 words). Six live Demo Day presentations and 15 additional AISL Cohort 4 capstone submissions, with links to Cohort 1, Cohort 2, and Cohort 3 posts |
| [How I Updated the DataTalks.Club Survey](claw-drafts/datatalks-club-community-survey-2026-2027.md) | draft | 2026-12-12 | Compares the previous survey with this year's questions about jobs, coding agents, and AI evaluation. |

## Interviews

Detailed summaries of podcast episodes, YouTube interviews, and other conversations.

| Title | Status | Last Updated | Description |
|-------|--------|--------------|-------------|
| [AI Agents for Marketing: Static Ads, UGC Video Ads, and the Full Workflow](interviews/ai-agents-marketing-ads-workflow.md) | draft | 2026-11-13 | Cody Schneider's step-by-step workflows for using coding agents to produce static ads, AI avatar UGC video ads, and the data feedback loop that ties performance to creative decisions |
| [Productizing Services: A Ten-Step Blueprint to $100K/Month](interviews/productizing-services-ten-step-blueprint.md) | draft | 2026-10-12 | Ten-step process for turning custom service work into a scalable productized offer, from niche selection to marketing funnel |
| [Productized AI Service Offers: From Trading Time to Selling Outcomes](interviews/productized-ai-service-offers.md) | draft | 2026-10-16 | Live coaching session on designing a productized AI service offer: backwards math, market research, three-tier pricing, sales materials |
| [First 10 SaaS Customers: A Repeatable Playbook](interviews/first-10-saas-customers.md) | draft | 2026-10-16 | Rob Walling's playbook for finding first 10 B2B SaaS customers: marketing before coding, ICP selection, six acquisition tactics |
| [AI Content Machines: How Creators Build Anti-Slop Writing Systems](interviews/ai-content-machines.md) | draft | 2026-10-09 | Research on AI content creation systems: Lieberman's Content Machine, OpenClaw's agent team, Koe's validation-first workflow, with a prompts directory |
| [AI Tools Assessment: A Productized Service Business Model](interviews/ai-tools-assessment-business.md) | draft | 2026-10-09 | Corey Ganim's $999 AI tools assessment for small businesses: four delivery phases, six upsells, seven client acquisition methods |
| [Jonathan Courtney on the Promoter Blueprint: AI Marketing with Claude Code](interviews/jonathan-courtney-promoter-blueprint-ai-marketing.md) | draft | 2026-10-09 | Four-step Promoter Blueprint framework and live Claude Code workflow for AI marketing from The Startup Ideas Podcast |

## Research

See [Research Articles](research/_index.md) for the current research and investigation topics.

## Workflow

1. Store each Markdown article in the most specific matching subfolder.
2. Route all AI Shipping Labs material under articles/ai-shipping-labs/; use its content/, plans/, and interviews/ subfolders where appropriate.
3. Put general marketing and distribution material in articles/marketing/.
4. Keep special repository documents underscore-prefixed and metadata in articles/_meta/.
5. Search all subfolders before creating a new article, then update this index and any applicable child index.
6. The Telegram bot collects new materials in inbox/raw/; use /process to turn them into article updates.
