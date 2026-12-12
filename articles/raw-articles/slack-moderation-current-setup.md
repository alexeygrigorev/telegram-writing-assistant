---
title: "Slack Moderation: How the Current System Works"
created: 2026-12-03
updated: 2026-12-12
tags: [datatalksclub, moderation, slack, automation]
status: draft
---

# Slack Moderation: How the Current System Works

The DataTalks.Club Slack workspace runs an automated moderation system that replaced the previous manual emoji-reaction system (Au-Tomator Lambda on AWS). The previous system is described in the Substack article [Building and Maintaining a Slack Moderation Bot](https://aishippingblog.com/p/building-and-maintaining-a-slack). This article covers how the current system works: how people get in, how messages are moderated, and how bans happen [^1].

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

## Getting In: Invites

Moderation starts before anyone posts. There's no public Slack invite link anymore, and getting in is a reviewed application on the DataTalks.Club website. This part is new: the first version shipped on 16 November 2026, and most of December went into making it actually work [^3].

Before that, invites were manual. Applications came through an Airtable form, and sending invites from Airtable was a daily bot task, the most frequent manual operation in the October automation snapshot. If Slack said an invitee's account was deactivated, that person was banned: the invite was skipped and the account was never reactivated [^4].

The current flow:

1. Entry point is the website. No anonymous form: first a site account with a confirmed email, then a short profile. If the trusted roster says the person is already a Slack member, they see "You're already in" and no application is created.
2. Two approval paths. Member vouching: an existing member vouches for the applicant through a personal link, with an explicit warning that if the vouched person turns out to be a spammer, both accounts can be suspended. The first valid vouch approves the application automatically and sends the invite. Or LinkedIn verification for people who know nobody: the application gets a one-time code, the applicant publishes a templated post with the code from an identity-verified LinkedIn profile and sends the URL, and a reviewer checks it against a four-point checklist.
3. After approval the site issues a DTC invite: bound to the applicant's account, single-use, valid for 24 hours, stored only as a digest. The real Slack link behind it's a write-only encrypted setting that can be rotated without a deploy and never appears in code or audit logs. A native Slack admin invite or a shared link bypasses the whole flow and isn't an acceptable substitute.
4. Every moderator decision sends the applicant exactly one email with the reason or the next step. Course, event, newsletter or partner codes don't approve an application. It stays pending.

There's no captcha in this flow. Spam protection comes from the account, the verified email, a human vouch or LinkedIn identity verification, and a rate limit of 30 mutations per minute per identity. A public Slack link no longer exists.

Two more pieces connect invites to moderation:

- Invitation graph. When membership is confirmed, the site records who vouched for whom. If an incident happens, the suspended unit is a branch: the direct voucher plus everyone invited downstream, at any depth. A preview and confirmation come before anything is suspended. Edges are never invented for baseline members or LinkedIn approvals.
- Join monitoring. A roster baseline is imported read-only, and every new join is classified: baseline, website-approved, needs review, or outside the flow. In enforce mode an outside-flow join creates exactly one ban item in the moderator app. After deactivation is confirmed, the site membership is suspended, an appeal is opened, and one email goes out. The appeal is the same vouch or LinkedIn path. Abuse bans can't be appealed.

Inside Slack, member invitations require admin approval and only admins can create invite links. The admin notifications that a member wants to invite someone are ignored completely: not approved, not denied, not reported [^4].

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

When a ban candidate is identified, the system posts them to the durable store, which emails `orin@dtcdev.click` with one email per incident. The subject includes the name, the exact user ID and the reason. The system detects already-deactivated users via `users.info` and skips them. Since 28 November 2026 the same request also materializes in DataOps: one ban-request item from the moderator app becomes exactly one task for Orin, with a checklist and the SOP attached, and a retry can never create a second task. The rules are strict: the idempotency key, the workspace, one member ID, one link to the decision in the moderator app, and the operator re-reads the decision itself instead of trusting the editable task text [^5].

The final click is still manual because the API does not support it, but the human doing it is not me. Orin, the community manager agent, deactivates the account in the Slack admin UI in a browser, signed in as Orin, verifies the row shows Deactivated, journals the outcome and reports one line. A pipeline request is an order: deactivate the identified user ID without asking me and without second-guessing the reason. The only exceptions are a test subject or a missing or ambiguous ID. "Check the moderation queue" means process it: ban everyone in the queue, verify, and reconcile it to zero open requests [^4].

Member reports work differently. They usually arrive as a DM to me with a screenshot and never create a queue request. Since 11 December 2026 a screenshot ban also checks the invitation graph: the recorded direct inviter and approver are looked up, and every eligible linked account is deactivated in the same pass. Reporters, owners, admins and bots are protected, and accounts are never reactivated [^4].

The automation handles everything up to the point of deactivation - finding candidates, archiving the messages, dispatching the notification - and an agent handles the click. What remains manual in the strict sense: closing stuck pre-email queue items with a button, reviewing join applications, and recovering a consumed invite when the membership never materialized [^1].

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

## What Broke and What We Fixed

The current setup is the result of a month of incidents. The ones that changed the design:

- October 2026: porting the old Au-Tomator bot lost the author DMs, so deletions happened silently and a member lost two posts without ever seeing the rules. The fix was a parity table between the old and new system, and the notification templates now come from the original Au-Tomator config.
- 21 November 2026: a ban request from 4 November sat open for 17 days because the agent judged the reason as "not a scam" and asked me instead of banning. The rule became a core rule of the moderation skill. A pipeline request is an order and the reason isn't judged.
- 28 November 2026: a queue check started with searching for a Slack connector instead of opening the live SOP, and the queue was declared unavailable without trying the documented reader. SOP first, including for status checks.
- 8-9 December 2026: "check the moderation queue" was executed twice as a status report, with open requests left unprocessed. The definition is now explicit: checking the queue means processing it to zero.
- 9 December 2026: course-member auto-approval was restored in the morning and removed completely the same day. Only staff, a vouch or LinkedIn approves now. The same day, transitive bans of all descendants were narrowed to branch suspension: direct voucher plus downstream invitees.
- 10 December 2026: pending applications had accumulated from people who were already in Slack. An already-member reconciliation was built, with preview and confirmation, expected to cover 53 applications.
- 11 December 2026: the upstream Slack link died. Approved applicants redeemed their DTC invites and hit a dead link, and the existing recovery paths refused used invites. The fix was operator recovery: rotate the destination first, invalidate the old token, send a fresh 24-hour invite. The same day, native Slack invites sent as a workaround were banned as a recovery path because they bypass the account-bound flow.
- 11 December 2026: repeated probes for a ban API were stopped. Deactivation is browser-only. SCIM and Slack Admin API aren't tried again unless I report a change. The DataOps ban tasks were also reclassified as browser-required, because headless sessions had been treating them as executable.
- 10-12 December 2026: the reviewer access for join applications broke repeatedly: Studio denied the reviewer and the CLI returned 403 while the login worked. The rule now is that CLI repair starts in parallel with restoring access, not after parking the task.

## Open Questions

What I still need before publishing:

- Production state: is join enforcement actually on, or still in observe mode? Were the 53-application reconciliation, the invite recovery and the pending-application reminder applied in production, or only built?
- Volumes: applications per day, vouch versus LinkedIn split, bans per week, false positive rate of the LLM decider. None of these numbers are in the repositories yet.
- Review criteria in practice: who gets approved or rejected on the LinkedIn path, and are there limits on vouching?
- What the transition from the Airtable form to the website flow looked like, and whether Airtable is fully retired.

## Sources

[^1]: [20261203_130416_alexey_msg1796303056_transcript.txt](../../inbox/used/20261203_130416_alexey_msg1796303056_transcript.txt)
[^2]: Code research of `/home/alexey/git/slack-moderation/` repository
[^3]: DataTalksClub/website commits: `76a661fe` (2026-11-16, Slack approval, vouching and join monitoring), `a681847e` (2026-12-09, account-bound invites, staff/vouch/LinkedIn only), `f68b8df7` and `a279fdf2` (2026-12-10, LinkedIn verification and vouch auto-invite), `2cbb1a6f` (2026-12-09, invitation branches), `21382ae4` (2026-12-10, outside-flow enforcement and appeals), `ad1298f2` (2026-12-11, invite recovery after the upstream link died)
[^4]: alexeygrigorev/bots-management: `.agents/skills/slack-moderation-bans/SKILL.md` and `references/operator.md`; commits `960d4d9` (2026-10-17), `32f2e3b` (2026-11-21), `1290fbf` (2026-11-23), `a67be8c` (2026-12-11), `d8b289c` (2026-12-11); miss-logs in `agents/miss-logs/orin.md` and `agents/miss-logs/developer.md`
[^5]: DataTalksClub/dataops commits: `31df7a26` (2026-11-15, ad hoc queue), `2f7ebe68` and `b1c4525e` (2026-11-28, slack-mod-app ban requests become Orin tasks), `c8239b2b` (2026-12-11, ban tasks are browser-required)
