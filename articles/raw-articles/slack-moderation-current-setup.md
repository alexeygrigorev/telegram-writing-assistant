---
title: "Slack Moderation: How the Current System Works"
created: 2026-12-03
updated: 2026-12-03
tags: [datatalksclub, moderation, slack, automation]
status: draft
---

# Slack Moderation: How the Current System Works

The DataTalks.Club Slack workspace runs an automated moderation system that replaced the previous manual emoji-reaction system (Au-Tomator Lambda on AWS). The previous system is described in the Substack article [Building and Maintaining a Slack Moderation Bot](https://aishippingblog.com/p/building-and-maintaining-a-slack). This article covers how the current system works [^1].

## Architecture

The system is a polling-based bot that runs every 30 minutes as a systemd user timer on a Hetzner server. It polls all public Slack channels via the Web API (no event subscriptions) and applies deterministic rules plus an LLM decider [^2].

Key design decisions:

- No server or event subscriptions - pure polling via Slack Web API (`conversations.history`, `conversations.replies`)
- SQLite for local state - watermark tracking, audit records, author warnings, ban incident identity, jev decisions, promo post ledger
- A separate durable store app (`DataTalksClub/slack-mod-app` at `mod.dtcdev.click`) owns deleted-message storage, review UI, labels, ban queue, and training-data API
- Every deletion is committed to the durable store before calling `chat.delete`
- Failed runs never advance the watermark. LLM errors never cause deletion. File archive failures block that message's deletion

## The Five-Stage Pipeline

The moderation pipeline runs in `src/slack_moderation/job.py`:

1. Collection - fetches all public channels, scans parent history, fetches thread replies for active threads within the polling window
2. Deterministic rules - cross-channel spam detection (same/near-same text in 2+ channels within 24h), same-channel duplicates, obvious spam patterns, instant-ban categories (Upwork scam, link building, SEO, interview-proxy scam, etc.)
3. Template and placement rules - promotion channel templates with required fields, phone-screen length limits, one promo post per week per person, sloppy formatting detection, channel placement enforcement
4. LLM decider (jev) - calls OpenRouter's decisions endpoint with community rules from dtc-docs. Returns keep/review/delete with confidence. Live deletion at confidence above 0.90, review at 0.70-0.90
5. Local classifier - TF-IDF plus logistic regression, currently review-only due to insufficient validated training data

## How Test Cases Are Added

The test suite has 28 test files in `tests/`. Real production incidents generate regression tests. Many test files are named after specific incidents: `test_nov21_misses.py`, `test_ljc_miss.py`, `test_manual_actions.py` [^2].

Test fixtures in `tests/fixtures/` contain anonymized JSON snapshots from real Slack messages. The `data/gold.jsonl` file contains a 45-day gold set built from real decisions using `scripts/gold_set.py`. Parametrized pytest tests cover multiple timezone formats, greeting variants, and scam patterns.

The evaluation scripts in `scripts/` include precision/recall evaluation against labeled data, stratified by rule family, and jev evaluation against the gold set.

## Banning

Slack does not have a ban feature outside Enterprise plans. In the free/standard workspace, there is no API for deactivating users. Banning has to be done manually through the admin page, which is inconvenient [^1].

The moderation system automates the identification of ban candidates [^2]:

- Cross-channel spam in 3 or more channels - same/near-same text by one author in at least 3 distinct public channels within 24h
- Instant-ban categories - a single post matching patterns like US-person/Upwork scam, link building, household gig in #jobs, US-partner profit-sharing scam, interview-proxy scam
- Repeat after warning - an author warned about a duplicate/cross-channel post who reposts the same/near-same text within 30 days
- Repeated #jobs violations - 3 or more live #jobs removals within 30 days

When a ban candidate is identified, the system posts them to the durable store, which emails `orin@datatalks.club` with one email per incident. The admin DM includes the account profile link and admin page link for manual deactivation. Already-deactivated users are detected via `users.info` and skipped.

The automation handles everything up to the point of deactivation - finding candidates, archiving evidence, dispatching the notification - but the final click in the Slack admin page is still manual because the API does not support it [^1].

## Author Notifications

When a message is removed, the author receives a DM with the canonical Au-Tomator notification text plus a "What needs fixing" explanation. The notification templates are ported from the original Au-Tomator Lambda and use the exact same YAML config (`au_tomator_config.yaml`). Notifications deduplicate by author and incident.

For greeting-only removals in #welcome, the author receives a welcome intro template with instructions for a proper introduction instead of a standard moderation notice.

## Reporting

Admin reports are sent as Slack DMs to Alexey in Russian:

- Short parent DM: "Moderation HH:MM - deleted N, for review M"
- Detail replies in thread with channel, author, 200-char preview, reason, permalink, archive link
- Ban candidates section with labeled profile links
- Local markdown copies saved to `~/tmp/agent-reports/slack-moderation/`
- Full structured report posted to `mod.dtcdev.click`

## Technology Stack

- Python 3.11+ with uv and hatchling
- httpx for all HTTP (Slack API, OpenRouter, durable store)
- OpenRouter decisions API (`~typesafe/jev-latest`) for the LLM decider
- Dapier (credential proxy at `dapier.dtcdev.click`) fetches Slack tokens at runtime
- Optional Opik tracing for jev decisions
- systemd user timers on Hetzner for scheduling
- First-failure alerts via ops email (Gmail API) plus Hub intake system
- Deadman timer checks every 15 minutes

## Sources

[^1]: [20261203_130416_alexey_msg1796303056_transcript.txt](../../inbox/used/20261203_130416_alexey_msg1796303056_transcript.txt)
[^2]: Code research of `/home/alexey/git/slack-moderation/` repository
