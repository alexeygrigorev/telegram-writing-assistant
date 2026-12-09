---
title: "DataTalks.Club Migration to the New Website (September-December 2026)"
created: 2026-12-07
updated: 2026-12-09
tags: [datatalksclub, migration, infrastructure]
status: draft
---

# DataTalks.Club Migration to the New Website (September–December 2026)

Compiled on 2026-12-07 on `win35` (`DESKTOP-FP4OP26`) from the migration log bundle (`dtc-site-migration-log-bundle.tar.gz`), `DataTalksClub/website` git history, Hub intakes, Grok Bot chat exports, and win35-local worktrees and artifacts. Revised on 2026-12-07 (Alexey, `t4347u`): the October AWS → Contabo hosting move and its cost numbers were removed (Alexey described that move himself), and a section on the Grok Bot chat logs was added (§6). All timestamps are in Europe/Berlin (`CEST = UTC+2` through 2026-10-25 02:59, `CET = UTC+1` from 2026-10-25 02:00 onward) unless explicitly marked `UTC`/`Z`.

## 1. Summary

Between September and December 2026, DataTalks.Club consolidated its fragmented web footprint—a static Jekyll site across four GitHub Pages repositories (`datatalks.club`), a standalone Course Management Platform (`courses.datatalks.club`, CMP), a separate Astro Academy site (`academy.datatalks.club`), Luma event pages, Mailchimp newsletters, and AWS ECS/RDS infrastructure—onto a single database-owned Django 5.2 application (`DataTalksClub/website`) hosted on two Contabo VPS nodes running Coolify behind Amazon CloudFront and Route 53 [`01-chronological-raw-log.md`; `website-repo/_docs/runbooks/production-hosting-and-dns-migration.md`]. The new-site move itself unfolded in two major waves: an intensive parity, SEO, and Academy integration sprint throughout November 2026, and a two-step production cutover on 5 December 2026—Phase 1 replacing the static apex at 17:30 CET and Phase 2 activating scoped `courses.datatalks.club` ingress at 20:09:31 CET after a write freeze and final CMP data delta [`hub/intakes-dump.md` `001255f9`, `83188c2a`]. Post-launch days (6–7 December) surfaced and resolved several real production issues—including an accidental `/academy/` `noindex`, legacy backlink 404s, a 9-minute newsletter-spike 503 outage, a `/courses/register/finish/` 500 bug affecting 141 eligible registrants, seven unintended rollbacks from parallel agent sessions, and origin p95 latency around ~2 seconds—while leaving a structured 25-item site-speed program actively underway [`reports/prod-outage-2026-12-07/recovery-final.md`; `hub/intakes-dump.md` `3e09165f`; `reports/site-speed/plan-2026-12-07.md`].

## 2. Why We Moved

1. Unifying fragmented sites and SaaS tools into one database-owned platform. Previously, `datatalks.club` stitched together four static GitHub Pages repositories (`/`, `/docs`, `/faq`, `/podwiki`) built via Jekyll/Rustkyll, while courses ran separately on CMP (`courses.datatalks.club`), Academy ran as a standalone Astro/S3 site (`academy.datatalks.club`), live events lived on Luma (and historically Eventbrite), newsletters ran on Mailchimp, and operational forms relied on Airtable [`reports/2026-11-09-site-migration-plan.md` §1; `website-repo/_docs/runbooks/production-hosting-and-dns-migration.md` §1.2, §7; `bots-management/dtc-website-migration-README.md`]. Consolidating into `DataTalksClub/website` (Django 5.2 / Python 3.13 on shared `community-base`) unified public content, reusable `Course` + `Cohort` modeling, native event registrations, Studio/CLI authoring, and member profiles [`website-repo/_docs/specs/09-migration-rollout-roadmap.md`].
2. Replacing Mailchimp for email. Moving the ~130k-subscriber weekly newsletter from Mailchimp Premium (€704–727/mo) to self-hosted Relay over Amazon SES reduced per-send postage to ~$13.12 per 131k-email send [`grok/grok-migration-messages.md` `msg#9225`]. The October hosting move from AWS to Contabo is described separately by Alexey and is not covered here.
3. DNS and edge flexibility. GoDaddy DNS could not alias the apex domain to CloudFront (only GitHub Pages' four static anycast A records), making a move to Route 53 mandatory for CloudFront apex hosting [`website-repo/_docs/runbooks/production-hosting-and-dns-migration.md` §4].
4. Maintainability and authoring workflow. The static site required manual PRs to `datatalksclub.github.io` (with ~150 MB of media in git / 303 MB `.git`) and manual Luma-to-Mailchimp CSV exports [`production-hosting-and-dns-migration.md` §8; `reports/2026-11-25-dtc-authoring-cutover.md`]. The new site uses automated 10-minute Content Sync from `DataTalksClub/content` into `SyncedDocument` rows, the `dtc` CLI for events/certificates, and Studio for operational settings [`reports/2026-11-25-dtc-authoring-cutover.md`].
5. GDPR, privacy, and analytics hygiene. CMP lacked a user erasure feature; migrating ~27k+ accounts brought them under `community-base` retention/erasure machinery [`production-hosting-and-dns-migration.md` §12, §13.9]. Google Tag Manager (`GTM-K365CGB9`) was retired in favor of consent-gated, self-hosted Umami [`reports/2026-11-25-dtc-site-migration-status.md` §5.4].
6. Academy and SEO consolidation. Rather than keeping `academy.datatalks.club` as a separate site or reverse proxy, Alexey decided on 15 November 2026 (`t250u`, `t3604u`) to retire the subdomain and build `/academy/` natively inside `DataTalksClub/website` so all SEO authority, sitemaps, and JSON-LD schema live on `datatalks.club` [`grok/grok-migration-messages.md` `msg#5567`, `msg#5434`; `reports/2026-11-15-dtc-migration-orchestration.md`].

## 3. Timeline (Europe/Berlin)

| Date / Time (Berlin) | Event | Source |
| --- | --- | --- |
| 2026-08-07 | CMP source (`98a23528`) adopted into `DataTalksClub/website` (`7fdf0489`, merged `a77d4871`); Relay forked from Datamailer (`12a93bb`). | `reports/2026-11-16-cmp-website-drift.md` §1; `production-hosting-and-dns-migration.md` §11E |
| 2026-08-29 22:46 | Initial Luma historical export captured (166 events, 51,924 rows). | `website-repo/_docs/migration-checklist.md` |
| 2026-09-02 | Master runbook finalized with owner decisions D1–D27 (two-stage apex swap, Relay email, website-only cost bar). Stage 1 executed: static `datatalks.club` moved from GitHub Pages to S3 + CloudFront (302s for `/docs/`, `/faq/`, `/podwiki/`). SES quota confirmed at 150,000/24h, 50/s. | `website-repo/_docs/runbooks/production-hosting-and-dns-migration.md` §3.1, §7, §11E |
| 2026-10-03 – 10-04 | CMP cut over to Relay (`e66f8ea`, `eccc58c`). | `reports/2026-11-16-cmp-website-drift.md` |
| 2026-11-08 16:20 | Alexey confirms intent to move to `prod.datatalks.club` ("это наш будущий сайт я хочу на него переезжать"). | `grok/grok-migration-messages.md` `msg#10135` |
| 2026-11-09 | Migration plan report concludes apex swap is not yet safe (no newsletter signup, no analytics, `NOINDEX=True` hardcoded, missing routes). | `reports/2026-11-09-site-migration-plan.md` §0 |
| 2026-11-15 14:04 – 22:02 | Alexey asks for status and mandates planning site move + Academy SEO together (`msg#5572`, `t3563u–t3579u`), retiring `academy.datatalks.club` without 301s (`t250u`), and leaving Luma (`msg#5523`). Morning audit shows 234/846 static URLs 404. Parallel sprint (`bf3a67fb`) merges 12 PRs: 215/215 podcast `.html` 301s (`9a6ec0b2`), `/people` + static 301s (`a4a3a6a9`), 702 `/podwiki/` → `/wiki/` (`ac4060b6`), `/feed.xml` (`2c4fb93f`), canonical/robots (`d6a8891b`), GenMedia import (`647a5c51`), and 188 Luma events / 55,426 rows → 56,067 `EventRegistration` rows. Academy proxy PR #514 reverted 30 min later by PR #516 (`t3604u`) in favor of native Django `academy` app (PR #518). Parity reaches 853/854 by 22:02. | `grok/grok-migration-messages.md` `msg#5572`–`5434`; `hub/intakes-dump.md` `bf3a67fb`; `reports/2026-11-15-dtc-migration-orchestration.md`; `git/website-git-log.tsv` `8fdc0e0c`, `f5ce3250`, `13dc7c50` |
| 2026-11-16 | All migration changes verified in `main` (`aa172a3a`) and deployed (`6cdfd5c6`, `t3711u`). CMP ↔ website drift audit completed (262 post-fork commits, `835873e9`). | `reports/2026-11-16-website-migration-all-in-main.md`; `reports/2026-11-16-cmp-website-drift.md` |
| 2026-11-20 – 11-21 | Native certificate generation pipeline (`banner-generator` Lambda + S3 + Studio) provisioned and verified in preview (`aa1a414f`, PR #537). | `reports/2026-11-20-dtc-site-certificates.md`; `hub/intakes-dump.md` `aa1a414f` |
| 2026-11-23 | Cutover runbook drafted (not executed). Remaining-items audit (`842c3096`, `t3937u–t3939u`) ships new illustrations (PR #543); OAuth sign-in 500 and explicit DNS go remain open. | `reports/2026-11-23-dtc-cutover-runbook.md`; `reports/2026-11-23-dtc-migration-remaining.md` |
| 2026-11-25 | Alexey (`t378u`) wants migration finished this week. Authoring cutover guards old repo (`datatalksclub.github.io#130`) and fixes events publish/banner uploads (PRs #558, #562). Full SEO audit (`269f55e9`) crawls 2,093 sitemap + 1,576 old URLs. Apex cutover mechanics merged (PR #564 `8b3f8844`, PR #561 OAuth 500→404, PR #571 page-cache noindex fix). Static sitemap parity reaches 857/858. | `reports/2026-11-25-dtc-site-migration-status.md`; `reports/2026-11-25-dtc-authoring-cutover.md`; `reports/2026-11-25-dtc-new-site-seo-audit.md`; `reports/2026-11-25-dtc-cutover-checklist.md` |
| 2026-11-28 – 12-01 | Academy schema (`a9573e8c`), persistent `@id`/`sameAs` JSON-LD (`dc2af4f1`), lost-backlink 301s (`58222976`), and pre-cutover SEO quick wins (`9403d565`, `t473u`) merged. | `hub/intakes-dump.md` `a9573e8c`, `dc2af4f1`, `58222976`, `9403d565` |
| 2026-12-02 17:07 – 20:57 | Alexey asks for total registrations from the new site (`msg#162061`), exposing that Nov 15 import stopped at 1,300 rows. Fixed (`e64902c7`, `b7190bf6`, `d67c2747`): imported 44,587 course registrations and 34,027 enrollments (0 emails sent). | `grok/grok-migration-messages.md` `msg#162061`; `hub/intakes-dump.md` `d67c2747` |
| 2026-12-04 | CMP waitlist migration (`92f5a917`: 831 AI Dev Tools + 1,571 ML Zoomcamp moved). Read-only CMP parity audit (`15779627`) confirms apex still on `AmazonS3` and logs 35 parity items (14 verified, 20 gaps, 1 unverified live). | `hub/intakes-dump.md` `92f5a917`, `15779627`; win35 `dtc-website/.tmp/2026-12-04-cmp-website-parity-audit.md` |
| 2026-12-05 12:19 – 12:59 | Readiness assessment says "Not ready yet"; origin apex/www Traefik routers fixed at 12:45 (`machine-management` `2853caf`, `1ab10a80`). | `reports/2026-12-05-dtc-cutover-readiness.md`; `hub/intakes-dump.md` `1ab10a80` |
| 2026-12-05 14:23 – 14:58 | Alexey opens AWS Gate for 8h and orders two-step cutover: Phase 1 static apex (`001255f9`), Phase 2 `courses.datatalks.club` + CMP data (`83188c2a`). At 14:58, multi-SAN ACM cert applied on CloudFront `E1VNMGFFIXBOXX` (`0f6348e6`, `aws-infra` PR #190). | `hub/intakes-dump.md` `001255f9`, `83188c2a`, `0f6348e6` |
| 2026-12-05 14:29 – 16:59 | Final Phase 1 parity fixes: flat podcast 301s (`5a269cdd`), 408 PodWiki archive 301s (`00d5e3dd`, `0679a393`), course landing contracts (`9e04f1d5`, `b54adbba`), 424/424 Playwright pass (`6a08f76c`). Full 1,678-path pre-switch audit passes on prod at 16:59. | `hub/intakes-dump.md` `001255f9`, `00d5e3dd` |
| 2026-12-05 17:04 – 17:30 | `associate-alias` fails on missing TXT proof (added via Route 53); initial flip hits CloudFront 502 due to self-signed Traefik cert → immediate rollback to S3 → Let's Encrypt DNS-01 cert installed (`6379e5eb`) → re-flip succeeds. 17:30: Phase 1 LIVE ACCEPTED (`E1VNMGFFIXBOXX`, `a28b40c`): 1,678 URLs verified (643×200, 1,032 one-hop 301, 3 intentional 404, 0 canonical errors). DataOps SOPs/templates (37+7 docs, 31 templates) updated off `prod.datatalks.club`. | `hub/intakes-dump.md` `001255f9`, `0f6348e6`, `6379e5eb`; win35 `dtc-site-cutover-live/apex-readback.md` |
| 2026-12-05 17:34 – 20:22 | Phase 2 execution (`83188c2a`): Existing Google & GitHub OAuth apps configured on prod (17:54); 7-min isolated CMP rehearsal on throwaway Postgres (18:00); baseline CMP import (18:26–18:39); 240/240 legacy CMP aliases fixed (`d2135363`, live 19:39); Alexey authorizes proceeding while fixing Slack in parallel (19:40); scoped CMP write freeze (503 `Retry-After: 120`, 19:54) + final delta (27,840/27,840 learner claims, +33 late registrations, +1 submission); 20:09:31: scoped `courses.datatalks.club` Traefik ingress activated and freeze lifted; 20:11 live audit 240/240 one-hop 301→200; 20:16–20:21 Slack OAuth callback added and canary verified; 9 genuine approved post-cutover registrations by 20:22. | `hub/intakes-dump.md` `83188c2a`, `d2135363` |
| 2026-12-05 22:13 – 23:56 | Post-cutover cleanup removes `prod.datatalks.club` (`7f23ee68`) and preflight scripts (`49e007c6`). At 23:10–23:35 CET (`22:10–22:35 UTC`), an in-container `docker exec` import + 45 req/s crawler burst triggers 1,383×504 + 376×503 until rolling replacement ends it; `zero-downtime-deploys.md` and `deploy/oneoff.sh` committed (`d1bf0469`). | `git/website-git-log.tsv` `49e007c6`, `7f23ee68`, `d1bf0469`; win35 `HEAD:_docs/runbooks/zero-downtime-deploys.md` |
| 2026-12-06 | `/academy/` accidental `noindex` fixed (`daa6153f`, deployed 02:17; urgent follow-up `t556u` at 08:43). Alexey retires Luma. Old-URL check (1,224 URLs) → 22 priority 301s + 57-row full map shipped (`af6ee982`, `a97155e0`, `91856c52`); `X-Robots-Tag` removed from legacy 301s (`f336f9b8`, `a5cc7cc3`). Multi-model SEO cannibalization audit ordered (`msg#201815`). | `git/website-git-log.tsv` `daa6153f`, `a97155e0`, `91856c52`, `a5cc7cc3`; `hub/intakes-dump.md` `af6ee982`, `f336f9b8`; `bots-management/dtc-website-migration-README.md` |
| 2026-12-07 10:30 – 17:46 | 10:30–10:39: 9-min full 503 outage under Weekly #306 newsletter spike (156k emails); scaled 1→2 replicas, 1→8 GiB RAM (`fe5a0b4b`), fixed alert suppression from retired `prod.datatalks.club` (`dd66c01a`), added CloudFront `stale-if-error` (`d2a7fb82`). Before 11:53:30: `/courses/register/finish/` 500s (`b4bf25ec`, PR #598); recovery PR #602 (`b38f88e4`) delayed by CI breakage (`7452af92`) & Coolify 422 (`63728db6`), live 17:02, recovered & mailed 141/141 registrants by 17:46 after pacing around Relay WAF 403. 12:20: Alexey approves all 5 SEO cannibalization decisions (`t588u`; `certificate.datatalks.club` noindex `4b700a8e` live 42/42). 15:11–17:20: Rollback audit (`3e09165f`, `t4312u`) audits 245 commits and restores 7 unintended rollbacks. | `hub/intakes-dump.md` `dd66c01a`, `d2a7fb82`, `4b700a8e`, `3e09165f`; `reports/prod-outage-2026-12-07/recovery-final.md`, `recovery-progress.md` |
| 2026-12-07 18:19 – 21:10 | Site-speed Round 2 (`t4317u`, `aa624833`): origin p95 ~2.10 s (anon 1.42 s, logged-in 3.14 s) vs CloudFront Hit ~28–38 ms. Three parallel research sessions produce a 25-item speed plan (`plan-2026-12-07.md`); `jit=off`, FAQ prerender, OAuth `UserSession` index, `site_context` cache, Redis fail-open, and `/courses/<slug>/<cohort>` edge caching land same evening. | `reports/site-speed/plan-2026-12-07.md`, `recovered-19-20.md`, `2026-12-07.csv`; `hub/intakes-dump.md` `aa624833`, `ee31aa58` |

## 4. What Moved Where

| Surface / Layer | Before | After (Live as of 2026-12-07) | Source |
| --- | --- | --- | --- |
| Main site (`datatalks.club`, `www`) | Static Jekyll/Rustkyll (`datatalksclub.github.io` + `/docs`, `/faq`, `/podwiki` GitHub Pages; S3 + CloudFront Stage 1 from 2 Sep) | Django 5.2 / Python 3.13 (`DataTalksClub/website`) on Contabo Coolify (`contabo-a`, 2 rolling web replicas + 1 worker) behind CloudFront `E1VNMGFFIXBOXX` (`www` → apex 301). `prod.datatalks.club` removed. | `01-chronological-raw-log.md`; `hub/intakes-dump.md` `001255f9`; `reports/2026-12-05-dtc-cutover-readiness.md` |
| Courses (`courses.datatalks.club`) | Standalone CMP app on AWS ECS Fargate + Aurora PostgreSQL | Scoped Traefik ingress on `courses.datatalks.club` redirects 240+ legacy DTC course/cohort/registration/leaderboard/wrapped paths (one-hop 301/308) to `datatalks.club/courses/...`; `/api`, `/accounts`, `/admin`, Datamailer callbacks, and 5 legacy AISL cohorts remain on CMP (DNS A record unchanged). | `hub/intakes-dump.md` `83188c2a`, `d2135363`; `website-repo/_docs/runbooks/phase2-courses-cutover.md` |
| Academy | Standalone Astro/S3 site at `academy.datatalks.club` | Native database-owned `academy` Django app at `datatalks.club/academy/` (synced from `DataTalksClub/content`); `academy.datatalks.club` retired (`NXDOMAIN`, no 301s per `t250u`). | `reports/2026-11-15-dtc-migration-orchestration.md`; `reports/2026-11-25-dtc-site-migration-status.md` |
| DNS | GoDaddy (`datatalks.club`, `www`, `join` forwarders) + delegated Route 53 zone for `courses.` | Amazon Route 53 authoritative for `datatalks.club` + `www` (A/AAAA aliases → `E1VNMGFFIXBOXX`); `join.datatalks.club` on API Gateway v2. | `website-repo/_docs/runbooks/production-hosting-and-dns-migration.md` §4, §6 |
| App Hosting & Edge | AWS ECS Fargate + shared ALBs + NAT Gateway (`eu-west-1`) | Contabo Coolify v4.4.7 on `contabo-a` (`vmd210004`, web/Traefik) + `contabo-b` (`vmd210005`, data/Relay), GHCR images, AWS CloudFront + AWS WAFv2 in front. | `reports/2026-11-12-contabo-history.md` §2; `reports/prod-outage-2026-12-07/recovery-final.md` |
| Database & Backups | AWS Aurora PostgreSQL (`db.t3.medium`) + RDS `db.t4g.micro` + nightly RDS→S3 export | Self-hosted PostgreSQL 16 on `contabo-b` (`pg-shared`, `pg-relay`, accessed over WireGuard/`socat`), continuous WAL archival (PITR) to S3 (2d local / 14d S3, 26 s DR raise RTO), VictoriaMetrics backup telemetry. | `reports/2026-11-12-contabo-history.md` §1–2; `reports/site-speed/plan-2026-12-07.md` |
| Email & Newsletters | Mailchimp Premium (~130k list) + Datamailer + AWS SES | Relay (`relay.datatalks.club`, on `contabo-b` behind CloudFront + WAF) over Amazon SES `eu-west-1` (150k/24h, 50/s) for both weekly newsletter and transactional mail. | `production-hosting-and-dns-migration.md` §11E; `reports/2026-11-12-contabo-history.md` §2 |
| Analytics & Search | Google Tag Manager (`GTM-K365CGB9`) | Self-hosted, consent-gated Umami (`umami` on `contabo-a`); GTM removed; GSC domain property verified via Route 53 TXT; IndexNow enabled (`4a5d7c9c`). | `reports/2026-11-25-dtc-site-migration-status.md` §5.4; `git/website-git-log.tsv` `4a5d7c9c` |
| OAuth / SSO | CMP Google, GitHub, and Slack OAuth apps | Existing CMP Google, GitHub, and Slack OAuth apps reused on `datatalks.club` (preserving legacy callbacks); email/password + magic-link also supported. | `hub/intakes-dump.md` `83188c2a` |
| Content, Events, Certs & Ops | PRs to `datatalksclub.github.io`, Luma events, `zoomcamp-scoring` cert scripts, DataOps SOPs pointing to Luma/static | `DataTalksClub/content` 10-min Content Sync (`SyncedDocument`, except `_people/` interim sync from `dtc-main-site`), S3 media (`dtc-website-media`), native events + `dtc` CLI (Luma retired 6 Dec), `banner-generator` Lambda + Studio certificates (`s3://certificate.datatalks.club`, `noindex` header), 44 DataOps KB docs + 31 workflow templates updated to `datatalks.club`. | `reports/2026-11-25-dtc-authoring-cutover.md`; `reports/2026-11-20-dtc-site-certificates.md`; `bots-management/dtc-website-migration-README.md`; win35 `dtc-site-cutover-live/apex-readback.md` |

## 5. Problems, Incidents, and Rollbacks

### A. November 2026 — Preparation Reverts & Preflight Catches
- `/academy/*` reverse-proxy revert (Nov 15): PR #514 (`8fdc0e0c`) proxied `/academy/` to CloudFront, but was reverted 30 minutes later by PR #516 (`f5ce3250`, `t3604u`) in favor of a native Django app (PR #518 `13dc7c50`) [`reports/2026-11-15-dtc-migration-orchestration.md`].
- Pre-cutover traps caught early (Nov 25): Preflight caught `X-Robots-Tag: noindex` sticking on anonymous page-cache hits even when `DTC_APEX_CUTOVER=true` (fixed PR #571), events publish 500 on `FOR UPDATE` outer join (PR #558), CloudFront WAF blocking >8 KB banner POSTs (fixed via chunked upload PR #562), and WAF blocking SEO audit crawlers at ~1,000 req/5 min/IP [`reports/2026-11-25-dtc-cutover-checklist.md`; `reports/2026-11-25-dtc-authoring-cutover.md`; `reports/2026-11-25-dtc-new-site-seo-audit.md`].

### B. December 5 — Cutover Day Incidents
- 17:04–17:15 CET — `associate-alias` TXT failure & CloudFront 502 rollback: `aws cloudfront associate-alias` failed (`IllegalUpdate`) until additive TXT proof records were added in Route 53. The first alias move immediately returned CloudFront 502 because Traefik served its self-signed default cert for `datatalks.club`/`www` (ACME HTTP-01 had hit 403 → Let's Encrypt 429). The operator rolled aliases back to static S3, issued a Let's Encrypt DNS-01 cert (valid to 2027-03-05), installed it root-only under `/data/coolify/proxy/website-apex-origin` (`6379e5eb`), and re-flipped cleanly by 17:30 [`hub/intakes-dump.md` `0f6348e6`, `6379e5eb`].
- 23:10–23:35 CET (22:10–22:35 UTC) — Memory starvation + crawler burst (1,383×504, 376×503): A registrant import started via `docker exec` inside the single 1 GiB web container (swap grew 31 MB → 374 MB) coincided with a single crawler hitting uncached podcast pages at ~45 req/s (5,882×`499`). Traefik returned 1,383×`504` then 376×`503` after Docker marked the container unhealthy. A rolling replacement booted at 23:34 and ended the outage (killing the exec'd import, exit 137). Led directly to `deploy/oneoff.sh` and `_docs/runbooks/zero-downtime-deploys.md` (`d1bf0469`) [win35 `HEAD:_docs/runbooks/zero-downtime-deploys.md`].

### C. December 6–7 — Post-Launch Incidents, Outages, and Rollbacks
- Accidental `/academy/` `noindex` (Dec 5–6): Launch shipped `noindex, nofollow` on `/academy/` public pages; fixed in `daa6153f` (deployed Dec 6 02:17 CET; urgent check `t556u` at 08:43) and extended to cookie-free public pages (`684074f8`) [`git/website-git-log.tsv` `daa6153f`; `grok/grok-migration-messages.md` `msg#199407`].
- Legacy backlink 404s & `X-Robots-Tag` on 301s (Dec 6–7): Probing 1,224 old URLs surfaced 22 priority externally linked 404s and 57 total target-map redirects (`af6ee982`, `91856c52`); `a5cc7cc3` stopped sending `X-Robots-Tag` on production 3xx redirects (`f336f9b8`, verified 62/62) [`hub/intakes-dump.md` `af6ee982`, `f336f9b8`; `reports/old-url-check-2026-12-06/pattern-summary.md`].
- 9-minute full 503 outage & silent alerting blind spot (Dec 7 10:30–10:39 CET): Weekly #306 newsletter spike (156,385 emails) saturated the single 1 GiB web replica on uncached `/courses/` pages → ~5,992 5xx errors in the hour. No alert fired because `coolify-healthcheck` and `contabo-deadman` were still probing retired `prod.datatalks.club` (permanent DNS `rc=6`), holding the incident gate open and suppressing the real 503. Fixed by scaling to 2 replicas × 8 GiB (`fe5a0b4b`), removing the retired host + adding escalation (`dd66c01a`), and adding CloudFront `stale-if-error=86400` + S3 503 fallback (`d2a7fb82`, PR #600) [`hub/intakes-dump.md` `dd66c01a`, `d2a7fb82`; `grok/grok-migration-messages.md` `msg#209686`].
- Course registration confirmation 500s & Relay WAF recovery block (Dec 7): `POST /courses/register/finish/` threw 500 (`select_for_update` on nullable join; 781 error lines, 236 tokens, 188 people, 141 eligible unrecovered; fixed before 11:53:30 via PR #598 `933bb451`). Recovery PR #602 (`b38f88e4`, merged 14:45) was delayed until 17:02 by unrelated CI breakage (`7452af92`) and a Coolify 422 deploy bug (`63728db6`, fixed `5d22cce3`). During recovery mail dispatch, `contabo-a` IPv4 hit Relay's CloudFront WAF (~100 req/5 min), killing 107/141 sends after 34 succeeded (compounded by 200 retrying contact-sync jobs). Staggering those jobs and pacing resends (3.5 s, then 12.5 s) delivered 141/141 real recovery emails (0 duplicates) by 17:46 [`reports/prod-outage-2026-12-07/recovery-final.md`, `recovery-progress.md`].
- Retired `prod.datatalks.club` course webhooks (Dec 7 09:42 CET): Three course repos (`llm-zoomcamp`, `ai-dev-tools-zoomcamp`, `machine-learning-zoomcamp`) failed `Notify course platform` with DNS errors until `COURSE_REPOSITORY_WEBHOOK_URL` was repointed at 12:31 CET (`e43a0cd7`) [`hub/intakes-dump.md` `e43a0cd7`].
- Seven unintended rollbacks across 245 commits (Dec 6–7): After Alexey spotted uploaded PNG banners replacing HTML/CSS `.event-art` (`t4312u`), intake `3e09165f` audited 245 commits and restored seven accidental regressions caused by parallel agent sessions colliding: (1) `.event-art` replaced by `<img>`, (2) WCAG 1.4.12 registration-panel CSS dropped in merge `1898de07`, (3) `accessibility.js` focus guard weakened in `1898de07`, (4) 42 lossless WebP illustrations re-encoded lossy (`ef94dfe7`), (5) cohort Projects section hidden (`f9ec57ac`), (6) newsletter consent held until confirmation, and (7) 1-year social-card TTL cut to 60 s (`675e3f5b`). All seven were restored on prod (`4404bdfc`), and guard intake `d8a1f745` was filed [`hub/intakes-dump.md` `3e09165f`].
- Slow origin latency (~2 s p95) on launch+2 (Dec 7): Real-traffic p95 hovered at 2.10–2.39 s (logged-in 3.14–3.44 s) due to cross-host WireGuard/`socat` Postgres RTT (8–20 ms × 20–58 queries), Postgres JIT, 11 MB `banner_image` BYTEA reads, `csrftoken`/`browser_timezone` cookie poisoning of CloudFront (~1,467 req/h), un-prerendered FAQ (8.2 s p95), OAuth `django_session` full scans (4.4–9.7 s), and Tailwind Play CDN [`reports/site-speed/plan-2026-12-07.md`; `grok/grok-migration-messages.md` `msg#217715`].

## 6. What the Grok Bot Logs Show (20 November – 7 December 2026)

This section was added on 7 December 2026 (Alexey, `t4347u`). It reads the Grok Bot chat logs of Developer, Marketer and Orin from 20 November to 7 December, cross-checked against the migration log bundle. Marketer's log was read with the transcript tools. Developer's own transcript was not readable from here, so its chat was read from the same Grok Bot search index that the bundle's `grok/grok-migration-messages.md` comes from. `msg#` numbers are message ids in that index. All times are Europe/Berlin.

The October hosting move from AWS to Contabo is left out on purpose, because Alexey has already written it up himself.

### 6.1 Before the launch (20 November – 5 December)

- 25 Nov, Marketer: Academy guides missing from the main domain. 11 finished Academy guides under `datatalks.club/academy/guides/...` returned 404 on the apex and were only live on `prod.datatalks.club`, so no non-brand Academy pages were indexed. Marketer passed this to Developer for the cutover (`msg#758`, `msg#757`).
- 25 Nov, Marketer: lost backlinks and temporary redirects. 51 old pages with external links returned 404 (links from 45 real domains, including towardsdatascience, Manning and dev.to). 740 `/podwiki`, `/docs` and `/faq` URLs answered with a temporary 302 to `datatalksclub.github.io`. `/slack` and `/events` returned 404 because of the trailing slash, and `/slack.html` alone had 86 referring domains (`msg#754`, `msg#753`).
- 25 Nov, Valeriia's feedback on the new site (relayed by Orin/Alexey): define one goal per page before writing it. On course pages, registration should be the main action, while joining the community, course materials and the LMS link should move out of the way (`msg#3471`). This became Hub intake `c1dd9b94`.
- 30 Nov, Marketer: sitemap not read by Google (found in Search Console). `https://datatalks.club/sitemap.xml` had last been downloaded by Google on 23.12.2020 (29 URLs, status pending), and the retired `academy.datatalks.club/sitemap.xml` was still listed. Developer resubmitted the sitemaps the same morning; Marketer verified at 10:14 that Google had fetched `/academy/` and `/podwiki/` without errors (`msg#76420`, `msg#77840`). Alexey approved five 301s on the new site only, for old podcast and Slack URLs that still get external links (`msg#90409`).
- 1 Dec, Marketer: Ahrefs redirect list. Ahrefs showed new top-10 rankings on old URLs, and each needed a one-to-one 301 to its own new page. Marketer also found that 254 of 531 old `/podwiki/` URLs went to the `/wiki` hub instead of their own page (`msg#149564`, Marketer 1 Dec 10:49).
- 2 Dec, Alexey found an incomplete data import through a registration count. Alexey asked for the total course registrations from the new site (`msg#162061`, 17:07). Developer found only 1,300 course registrations there (`msg#162161`), and Alexey said the count was wrong (`msg#162311`, 17:19). The cause: the CMP history import had stopped on 15 November (`msg#165682`). It was fixed the same evening: 44,587 course registrations and 34,027 enrollments imported, no emails sent.
- 5 Dec 07:41–08:14, Orin: a withdrawn podcast still visible. Event 454 (Sofiia Hordiienko's withdrawn podcast) was still live before the planned email to her (intake `5507aaaf`, `msg#192529`). By 08:12 it was gone from the new site, but the old static `datatalks.club/events.html` still listed it (`msg#188598`).

### 6.2 The launch and the days after (5–7 December)

- 5 Dec night, origin outage. At 23:10–23:35 an import run through `docker exec` inside the serving web container, together with a crawler burst, produced 1,383×504 and 376×503 (see §5 B). This led to `deploy/oneoff.sh` and the zero-downtime runbook.
- 6 Dec 01:25, Marketer: `/academy/` noindex (found by the OpenAEO audit). The Academy OpenAEO audit logged `X-Robots-Tag: noindex, nofollow` on all `/academy/` pages, including sitemap URLs (`msg#194258`). Marketer waited for Alexey's answer, and at 08:43 Alexey said it was a mistake from the launch and wanted it fixed immediately (`t555u`, `t556u`, `msg#194404`). The fix `daa6153f` had already reached prod at 02:17. Marketer re-verified all 26 Academy sitemap URLs at 08:47 (`msg#194835`). Marketer recorded the miss (waiting instead of escalating) as a rule in the seo-aeo skill (`msg#194833`).
- 6 Dec 12:40, Marketer: backlink 404s after launch. Marketer re-checked about 1,140 old URLs that outside sites link to: 1,072 OK and 22 real 404s. The worst were the old AI Dev Tools Zoomcamp post (12 domains) and the 2021 ML Zoomcamp page (8 domains). At 13:36 Alexey said old-post redirects are critical (`msg#195878`, `msg#197056`). The 22 redirects were live by 14:28, and Marketer verified each one landed on 200 after a single 301 (`msg#203316`).
- 6 Dec 14:46, Marketer: noindex on event and course-module pages (found by the DTC OpenAEO audit). `X-Robots-Tag: noindex, nofollow` was served on 431 `/events/<id>/<slug>` pages and 33 course module pages, all listed in the sitemap. The same message listed 21 old `/podwiki/` URLs returning 404 (`msg#203463`).
- 6 Dec 16:48, Alexey ordered a cannibalization audit. The same topic was covered by a wiki page, docs, a course/registration page and blog posts, so search engines could not tell which page should rank (`msg#201815`). The audit (1,487 URL rows) was ready at 21:54, and Marketer reviewed it at 22:32. Alexey approved all five decisions at 12:20 on 7 Dec (`msg#209734`).
- 6 Dec 22:32, Marketer: `X-Robots-Tag` on legacy 301s, and a false alarm about http. Marketer reported that every legacy 301 sent `X-Robots-Tag: noindex, nofollow`, for example `/slack.html` (308 clicks), in a 34/34 sample. That was real and was fixed (`a5cc7cc3`, verified 62/62). The same report said `http://datatalks.club/` returned 500. That was a false alarm: the 500 came from the internal proxy on the Grok box, and from Hetzner http returned a single 301 to https (`msg#219937`, `msg#219933`).
- 7 Dec ~08:30, Marketer's weekly sitemap scan: Academy overview PDF. `…/academy/ai-engineering/overview.pdf` returned 500 with `noindex` during the scan and 200 later. Three other Academy PDFs were reported as missing a canonical, which Marketer later corrected: their canonical was in the HTTP `Link` header, and the scanner only looked in the HTML (`msg#219928`, `msg#219926`).
- 7 Dec 10:30–10:39, 9-minute 503 outage. During the Weekly #306 send (156,385 recipients), clicks reached up to 1,400 requests/minute. The single 1 GiB web container hit its memory limit and failed its health check. Developer noticed at 10:37 while checking the newsletter send from Hetzner (`msg#202493`). The site was back at 10:39:30 (`msg#202764`). No alert fired, because the health checks still probed the retired `prod.datatalks.club` (see §5 C).
- 7 Dec, course registration 500s. In the same 10:43 report Developer saw 15 errors on `/courses/register/finish/` and checked whether load or a bug caused them. At 10:48 Developer confirmed a real bug: `select_for_update` on a nullable join. There had been no successful confirmation in 24 hours, 89 errors on 38 links, and it had been failing since 08:06, before the newsletter (`msg#202807`). At 11:48 Alexey asked for an explanation of why it broke and whether any alert had fired, and said to add alerts if there were none (`msg#202806`). The fix `933bb451` was on prod and tested at 11:56. Restoring the affected people was delayed: the Hub session writing the recovery command timed out, CI failed on contract tests, and from 14:59 prod was stuck on an old build because the new promote step failed with Coolify 422. The failure alert did not reach dev@ either (`msg#212082`, `msg#217605`). Prod got fresh code at 17:02. 141 eligible people were registered by the server (`msg#217745`). The apology email first reached only 34 of them because Relay's CloudFront WAF blocked the sends, and all 141 had it by 17:46.
- 7 Dec 15:09–17:15, unintended rollbacks (noticed by Developer, audit ordered by Alexey). Developer noticed that event pages showed uploaded images again instead of their own HTML banner (`msg#215460`). At 15:11 Alexey asked for an audit of all the rollbacks: "We shouldn't roll back things randomly" (`msg#215740`). The audit (`3e09165f`) went through 245 commits and found seven accidental regressions. The banner case looked like a misread of Alexey's `t4292u`, which was about Slack posts (`msg#216252`). The event banners were back to the native render at 17:15 (`msg#217699`).
- 7 Dec ~17:12–18:30, event confirmation emails rejected by Relay (found by Developer while testing). Alexey asked at 18:19 to check that event registration works (`msg#217743`). Developer registered a test address through the real form. Registration itself worked (723 new event registrations that day, 676 confirmed, no server errors), but from about 17:12 to 18:30 Relay rejected emails. A new rule failed a send when the site had no email template, and the DTC template did not exist yet. 14 emails were not delivered; 4 went later on their own and 9 were resent (`msg#218756`).
- 7 Dec 12:03–21:10, site speed. Developer started speed investigations at 12:03 (`msg#206391`). The root causes found were the database over WireGuard (8–20 ms per query, 20–58 queries per page), 11 MB BYTEA banners, Postgres JIT, cookies bypassing the CloudFront cache, and full scans of `django_session` in OAuth (`msg#219375`). At 21:10 origin p95 over the last 30 minutes was below 1 s for the first time (all 825 ms, anonymous 705 ms, logged-in 943 ms) (`msg#220167`). At 21:14 Alexey set a new target of p95 below 300 ms. At 21:31 the last-hour p95 was 841 ms, so the target was not met yet (`msg#220249`).
- 7 Dec 12:30–12:34, Bing Webmaster (Marketer asked, Orin checked). Bing still listed the old `podwiki` and `academy.datatalks.club` sitemaps, and its Academy sitemap showed 9 URLs while the live one had 27. Orin resubmitted both sitemaps (Academy now 27 URLs) and deleted the stale entries (`msg#214915`, `msg#214911`).

### 6.3 Who found what

| Date | Problem | Found by | Status on 7 Dec evening |
| --- | --- | --- | --- |
| 25 Nov | 11 Academy guides 404 on the apex; 51 linked old URLs 404; 740 temporary 302s | Marketer (backlink/domain-rating research) | Fixed before and during cutover (Academy native on apex; 301s) |
| 30 Nov | Main sitemap last read by Google in 2020; stale Academy sitemap in GSC | Alexey → Marketer (Search Console) | Resubmitted 30 Nov, verified by Marketer |
| 1 Dec | Old URLs ranking in Ahrefs need one-to-one 301s; podwiki URLs going to the hub | Marketer (Ahrefs report) | Redirect work `58222976` |
| 2 Dec | New site had only 1,300 course registrations | Alexey (asked for the count) | Import completed 2 Dec |
| 5 Dec 23:10 | 1,383×504 + 376×503 (in-container import + crawler) | Sessions / monitoring | `deploy/oneoff.sh`, zero-downtime runbook |
| 6 Dec 01:25 | `/academy/` noindex on sitemap URLs | Marketer (OpenAEO audit); escalated after Alexey at 08:43 | Fixed `daa6153f`, prod 02:17 |
| 6 Dec 12:40 | 22 linked old URLs 404 | Marketer (link check); Alexey: critical | Live 14:21, verified 14:28 |
| 6 Dec 14:46 | noindex on 431 event pages + 33 module pages; 21 podwiki 404s | Marketer (DTC OpenAEO audit) | Live check 21:38 on 7 Dec: example event and module pages 200 with no `X-Robots-Tag`; podwiki example 301 → `/wiki/` |
| 6 Dec 22:32 | `X-Robots-Tag` on legacy 301s | Marketer | Fixed `a5cc7cc3`, 62/62 |
| 6 Dec 22:32 | http 500 | Marketer, later corrected | False alarm (Grok box proxy) |
| 7 Dec 08:30 | Academy overview PDF 500 + noindex | Marketer (weekly sitemap scan) | Transient; PDF canonicals present in `Link` header |
| 7 Dec 10:30 | 9-minute 503 during newsletter spike; no alert | Developer (10:37, from Hetzner) | 2 replicas, alert fixed, `stale-if-error` |
| 7 Dec 08:06+ | `/courses/register/finish/` 500 | Developer (10:43–10:48, log check) | Fixed 11:56; 141/141 recovered and emailed by 17:46 |
| 7 Dec 15:09 | Seven unintended rollbacks (event banners etc.) | Developer noticed; Alexey ordered the audit | Restored (`4404bdfc`, 17:02) |
| 7 Dec 17:12 | Event confirmation emails rejected by Relay | Developer (test registration) | DTC template created; 13 of 14 resent/delivered |
| 7 Dec 12:30 | Stale sitemaps in Bing | Marketer → Orin | Resubmitted/cleaned 12:34 |
| 7 Dec | Slow origin (p95 ~2 s) | Alexey → Developer speed work | Below 1 s at 21:10; target 300 ms not met |

### 6.4 Patterns in the Grok logs

1. Most SEO defects after launch were found by Marketer's audits (OpenAEO audits, link checks, weekly sitemap scans), not by alerts. Alexey then set the priority, for example "redirects are critical" on 6 Dec and the urgent noindex fix.
2. Alerts were missing or silent for user-facing breakage. The 503 outage was masked by health checks on the retired host, no alert fired for the registration 500s (Alexey asked about this at 11:48), and the failed prod promote alert did not reach dev@.
3. Data and content regressions came from parallel sessions and deploy-pipeline changes: the seven rollbacks, the stuck prod promote (Coolify 422), and Relay rejecting emails before the DTC template existed.
4. One reported defect was a false alarm (http 500 from the Grok box proxy), and one was partly a scanner limitation (PDF canonicals in the HTTP header). Both were corrected by checking from Hetzner.

## 7. Numbers

| Category | Metric | Value | Source |
| --- | --- | --- | --- |
| Email Cost | Mailchimp Premium (250k tier) vs Relay/SES | €704–727/mo → $13.12 per 131,240-email send | `grok/grok-migration-messages.md` `msg#9225` |
| URL Parity | Static sitemap parity progression | Nov 15 AM: 612/846 (234×404) → Nov 15 PM: 853/854 → Nov 25: 857/858 (99.9%) | `reports/2026-11-15-dtc-site-migration-status.md`; `2026-11-25-dtc-cutover-checklist.md` |
| URL Parity | Phase 1 live cutover audit (Dec 5, 17:30) | 1,678/1,678 matched (643×200, 1,032 one-hop 301→200, 3 intentional 404, 0 canonical errors) | `hub/intakes-dump.md` `001255f9` |
| URL Parity | Phase 2 legacy `courses.` aliases (Dec 5, 20:11) | 240/240 (and 267/267 extended) one-hop 301→200 | `hub/intakes-dump.md` `83188c2a`, `d2135363` |
| URL Parity | Dec 6 backlink check & Dec 7 `X-Robots-Tag` proof | 1,224 old URLs → 57 redirects shipped (0 LOST); 62/62 3xx carry no `X-Robots-Tag`; `certificate.` 42/42 `noindex` | `reports/old-url-check-2026-12-06/pattern-summary.md`; `hub/intakes-dump.md` `f336f9b8`, `4b700a8e` |
| Data Counts | CMP DB & final Dec 5 freeze delta | 53 tables, 1,079,365 rows (93.2 MB gz); 27,840/27,840 learner claims, 45,658+ registrations (+33 late), 29,702 enrollments, 41,853 submissions, 250,980 answers, 15,240 peer reviews, 4,219 Wrapped | `hub/intakes-dump.md` `83188c2a`; `website-repo/_docs/runbooks/phase2-courses-cutover.md` |
| Data Counts | Events & editorial corpus | 188 Luma events (55,426 CSV rows → 56,067 `EventRegistration` rows); 55 articles, 215 podcasts, 100 books, 460 people, 466–467 events, 1,253 media rows | `reports/2026-11-15-dtc-migration-orchestration.md`; `2026-11-25-dtc-authoring-cutover.md` |
| Site Speed | Real-traffic origin Gunicorn latency (Dec 7, 19:15–20:15 CET, 9,673 req) | All: p50 265 ms / p95 2.10 s / p99 4.60 s; Anon: p50 201 ms / p95 1.42 s; Logged-in: p50 509 ms / p95 3.14 s (down from 4.88 s p95 pre-Round 1) | `reports/site-speed/recovered-19-20.md`; `hub/intakes-index.tsv` `44e283d8` |
| Site Speed | CloudFront edge cache Hit TTFB (Dec 7) | 26–38 ms steady (vs 122–196 ms synthetic Miss, 0.8–5.8 s origin p95 on heavy routes) | `reports/site-speed/2026-12-07.csv`; `recovered-19-20.md` |
| Activity | Website repo commits & win35 Hub sessions | 1,315 commits (Sep 19 – Dec 7; peak 220 on Nov 25, 186 on Dec 6, 137 on Dec 5); 1,189 win35 Hub sessions logged (Oct 31 – Dec 7) | `git/website-git-log.tsv`; `win35/win35-sessions.tsv` |

## 8. Lessons Learned

1. Two-phase cutover with reversible ingress beats a big-bang DNS flip. Splitting Phase 1 (apex) from Phase 2 (`courses.` Traefik allowlist without moving `courses.` DNS) let `/api`, `/accounts`, Datamailer callbacks, and five legacy AISL cohorts stay safely on CMP while redirecting 240/240 public DTC course routes and rolling back Phase 1 in minutes during the Dec 5 TLS 502 [`hub/intakes-dump.md` `001255f9`, `83188c2a`, `0f6348e6`].
2. Never leave retired hosts in healthchecks. Probing deleted `prod.datatalks.club` held the incident gate permanently open and completely masked the real 9-minute 503 outage on Dec 7 [`hub/intakes-dump.md` `dd66c01a`].
3. Never run heavy jobs via `docker exec` inside a serving web container. The Dec 5 night outage (1,383×504, 376×503) proved one-off imports must run in isolated, memory-capped containers (`deploy/oneoff.sh`) [win35 `HEAD:_docs/runbooks/zero-downtime-deploys.md`].
4. Treat CloudFront WAF as an operational constraint for internal traffic too. WAF rate limits tripped on SEO crawlers (~1,000 req/5 min), banner uploads (>8 KB), GitHub webhooks, and `contabo-a` IPv4→Relay recovery sends (~100 req/5 min). Treating WAF 403s as permanent failures and allowing unbounded job retries turns a brief rate limit into a self-inflicted block [`reports/prod-outage-2026-12-07/recovery-final.md`; `reports/2026-11-25-dtc-new-site-seo-audit.md`].
5. Guard `NOINDEX` per host, per cache layer, and per status code. Anonymous page caches skip URL resolution (leaving `noindex` stuck until PR #571), `/academy/` accidentally launched `noindex`, and 3xx redirects initially carried `X-Robots-Tag` [`reports/2026-11-25-dtc-cutover-checklist.md`; `hub/intakes-dump.md` `f336f9b8`].
6. Serialize or guard parallel agent sessions on `main`. Uncoordinated parallel sessions and direct pushes to `main` caused seven unintended rollbacks across 245 commits (`3e09165f`) and blocked emergency recovery deploys behind broken CI (`7452af92`, `63728db6`) [`hub/intakes-dump.md` `3e09165f`; `reports/prod-outage-2026-12-07/recovery-progress.md`].
7. Measure real-traffic p95 and fix cookie hygiene before blaming templates. Synthetic edge hits (28 ms) hid 2–3 s real-user origin latency caused by `csrftoken`/`browser_timezone` cookies bypassing CloudFront, cross-host WireGuard DB RTT, Postgres JIT, and 11 MB BYTEA banners [`reports/site-speed/plan-2026-12-07.md`; `grok/grok-migration-messages.md` `msg#207892`].

## 9. Post-Launch Performance Work (8–9 December)

Added on 2026-12-09 from the Developer orchestrator session on Hetzner (Claude Code, session `speedup`), which ran the speed work for two days: it measured production, had Fable subagents analyse the slow routes, filed Hub intakes with acceptance criteria and started Opus sessions on them. Numbers come from the production access log in VictoriaLogs on `contabo-a` (filter `label.coolify.resourceName:~"website-production"`), from the Google Cloud probe described below, and from `DataTalksClub/website` git history. Times are Europe/Berlin unless marked `UTC`/`Z`. The target for the whole effort: origin p95 under 300 ms for all, anonymous and signed-in requests.

### 9.1 Where it started and where it stands

| When | All p95 | Anonymous p95 | Signed-in p95 | Note |
| --- | --- | --- | --- | --- |
| Dec 7, 19:15–20:15 | 2.10 s | 1.42 s | 3.14 s | From §7, before this work |
| Dec 8, 07:05–08:05 | 371 ms | 196 ms | 575 ms | Baseline of this session, release `9fa865d` |
| Dec 9, morning | 40–90 ms | 30–70 ms | 90–220 ms | After Contabo live-migrated both servers at night |
| Dec 9, 16:24 (30 min) | 146 ms | 125 ms | 207 ms | Under target |
| Dec 9, 20:24 (30 min) | 1,067 ms | 849 ms | 2,128 ms | Web server in its slow state, see 9.4 |
| Dec 8 18:41 – Dec 9 18:41 (24 h) | 205 ms | 182 ms | 443 ms | 189,602 requests, 10 5xx |

The site is fast when the web server is healthy and misses the target when it is not. Most of the two days went into finding out which of the two was the case at any given moment.

### 9.2 What was changed

The work ran as rounds. Each round: measure per route (requests, p50, p95, count over 300 ms, statements in total and on the primary, CPU, cache calls), give each group of slow routes to a Fable analysis that reads the code and the logs, turn each analysis into a Hub intake, start an Opus session on it. 191 commits landed on `main` between Dec 8 and the evening of Dec 9.

Measurement first:

- The access log got per-request phases: thread wait, CPU, SQL count and time, statements on the primary separately, Redis calls, render time, outbound calls, GC pauses (`e0a0a015`, `1cd5148a`). Later the crawler family, the edge partition and whether the request had a query string (`ec57fdcc`). Without these fields none of the later findings would have been possible: the log said where each request spent its time.
- A probe tool on Google Cloud (`tools/site-speed-probe` in bots-management, commit `c63aa8ff` for the crawler mode). It starts small VMs in six regions (Berlin, London, New York, San Francisco, Singapore, Sydney), loads four pages in a browser, fetches 150 sitemap URLs the way Googlebot does, and deletes the VMs. Hetzner was too close to Contabo to say anything about real visitors.

Database round trips. The primary Postgres is on `contabo-b`, the web server on `contabo-a`, with WireGuard between them, so every statement on the primary is a network round trip:

- A streaming standby on the web server itself, and a read alias so that reads go there. Reads are pinned to the primary only after a request that really wrote, and the pin is released once the standby has replayed the write (`64a41360`, `23651733`, `ea7b0937`).
- PgBouncer in transaction mode in front of the primary (`2cf65dbb`, `24bd8a49`), with a 24-hour soak afterwards.
- Signed-in course pages no longer send any statement to the primary (`26dbbbf7`). Homework save sends only its write (`bd0ef54a`, `a758ecbf`). Sign-in callbacks read the standby until the session write (`465f1e83`). Registration, newsletter signup and Slack forms moved mail and follow-up work to a job on the worker (`30ce3947`, `4fbee0a9`, `039943dc`, `2c8abad1`).
- Password hashing moved to Argon2id at the fastest OWASP configuration (`f8afc8aa`).

Caching:

- A shared cache for the public half of signed-in pages: course, cohort, lesson, projects, member home (`21dd2d9f`, `294f840d`), then `/courses`, the dashboard context and homework statistics (`171004a7`, `c57aaeaf`, `8f76dd05`).
- The anonymous page cache is warmed per release (`cce9a030`), visitors who only carry a session cookie share the anonymous event page (`f1259e1e`), every `?t=` cue on a podcast page shares the cached episode (`84150c3d`), anonymous leaderboard pages are cached (`e20f7b40`).
- Two models were silently wiping the whole page cache. Saving an `EmailVerification` row or a `CourseCurriculumImportRun` row bumped the global cache generation, which orphans every cached page. One import job did it 1,299 times in ten minutes. After the fix (`24962dad`, `47ec3c2e`) invalidations went from 523 per 30 minutes to 0, and the cohort page p95 went from 564 ms to 276 ms.
- CloudFront: edge refresh after a release purges only what the release can have changed, never `/*` (`1cd15153`, `811ae88c`); quiet pages are kept at the edge for 24 hours (`7fe46722`); conditional requests get a 304 and `robots.txt` is cacheable (`497dbdee`); sitemaps carry `lastmod` (`ea680f07`).
- CloudFront price class changed to all edge locations (aws-infra `1d4221c`). Before it, visitors in Singapore were served from Marseille and visitors in Sydney from Los Angeles.

Bugs found on the way, fixed because they were in the logs:

- A browser script posted the visitor's timezone in a loop and got 400 each time (`0ac90bbe`).
- The project results page and the Studio submissions page returned 500 (`1836a9d6`, `15ec0259`).
- Anonymous requests bypassing the page cache: about 60% of them at 16:24 on Dec 9. The breakdown: something walking `/courses/<course>/<n>/leaderboard/<n>` across six courses, lesson pages with query strings, the sign-up form, FAQ data and old-URL redirects. After the fix the share was 3.6% over two hours.
- Old CSS and JavaScript file names returning 404: a page cached before a release still pointed at files the release had removed, and with 24-hour edge retention and about 20 releases a day that became a real risk. The deploy now carries earlier releases' static files.

### 9.3 What the numbers say per change

| Change | Before | After |
| --- | --- | --- |
| Models wiping the page cache | 523 invalidations per 30 min | 0 |
| Cohort page p95 (same fix) | 564 ms | 276 ms |
| Timezone POST loop | Failing requests all day | 0 |
| Anonymous cache bypass share | about 60% | 3.6% |
| Singapore, browser time to first byte on an edge hit | about 200 ms | 11–14 ms |
| Sydney, same | about 185 ms | 9 ms |
| Crawler view, London edge hit rate (150 URLs) | 47% | 93% |
| Crawler view, conditional requests answered 304 | 1% | 99–100% |
| Sign-in callback for returning members | 22 statements | about 10, 6 on the primary |
| Sign-in callback overall | median about 1 s in the slow hours | not moved |

Not every fix moved its number. The sign-in fix covered returning members, who are 8% of callbacks; 64% are new sign-ups (13 statements on the primary) and 22% are first links of an imported account (21). Registration POST still ran 20 statements, all on the primary. A 45-second member-home cache had 0 hits in an hour, because every release reset it. These went into the next round instead of being reported as done.

### 9.4 The web server itself

Contabo live-migrated both VPS in the night of Dec 9 (01:14–02:19), after a support ticket. The morning after was the fastest the site has been. From about 13:00 the web server `contabo-a` slowed down again while `contabo-b` did not.

A canary now runs every minute on both servers: the same fixed single-thread loop pinned to one vCPU, plus a Redis PING, a `SELECT 1` and pings. On Dec 9 between 15:20 and 18:33 `contabo-a` had 12 slow episodes covering 80 of 193 minutes and `contabo-b` had none. From 18:30 it was continuous: the loop took 55–78 ms of CPU against 11–14 ms before, while on `contabo-b` it stayed at 17 ms. The share of time missing from `/proc/stat` was 31–40% against 2–4%, with reported steal at 0. Disk write latency went from 0.55 ms to 12–17 ms at lower volume. The guest itself used about 3 of 16 vCPUs. The same request cost 4–6 times more CPU in the evening than in the afternoon: a page-cache hit took 3 ms of CPU at 16:30 and 19–29 ms at 19:30.

So the evening slowdown is CPU taken from the VM below the guest, which the guest cannot see as steal. The evidence went to the DataOps task for the reply to Contabo, asking to move `vmd210004` to a less loaded node.

Moving the database next to the web server was prepared (backup, PgBouncer with PAUSE, a rehearsed cutover) and then paused by Alexey on Dec 9: no move until every other option is tried. The measurements also argued for holding: if the web server itself is the slow machine, putting the primary on it moves the database onto the bad host.

### 9.5 What the fix sessions did to the site

On Dec 9 about twelve Opus sessions were pushing small commits straight to `main` all afternoon. From 15:00 there were 18–28 deploy runs an hour and about 6 of them reached production each hour. Each release restarted both web replicas (20–26 worker boots an hour against 4 in the morning) and re-rendered about 2,500 pages to warm the page cache. That warm took 48 seconds in the morning and 8–10 minutes in the evening, longer than the gap between releases, so the cache never got warm: misses went from 16–19% of anonymous requests at midday to 35–38%. The edge warm repeated the same work on request threads, 4,394 cache misses in one hour. Every cache was keyed by release, which is why the member-home cache never hit. Staging, on the same server, re-rendered 1,378 pages on every commit.

One release also exposed a rollout order bug: the replica that does not run migrations started first on an image that needed a new table, and its readiness check returned 503 531 times until the other replica had migrated.

The work to speed the site up was itself slowing it down. Round 2 on Dec 9 evening went after exactly that: production promotion every 30 minutes with the newest certified release instead of per commit, the migrating replica first, a quiet staging, a warm that a newer release cancels, caches that survive a release when nothing they depend on changed. New sessions are told to push two or three times per task.

Round 2 also covers the management API (every call paid about 230 ms of CPU for a PBKDF2 check and 7 rate-limit statements on the primary before the view ran; one 790 KB picture upload from the `dtc` CLI became 194 requests because of 4 KB chunks; the full event list ran 810–822 statements) and the sign-up, first-link and registration writes.

### 9.6 Mistakes in this stretch

- I told Alexey at 20:45 on Dec 9 that the evening slowdown was mainly caused by our own releases. An hour later the CPU analysis showed the provider host was the main cause and the releases the smaller one. My per-container CPU figures were 2–3 times too high (a rate over a container that lived four minutes), and builds did not run on the web server as I had assumed. I corrected it in the next report.
- I reported the timezone fix as live while deploys were blocked. Since then: check the deployed commit before saying something is live.
- New test files that were not registered with the CI adoption gate made `main` red three times on Dec 9 and blocked deploys for about half an hour. In the evening the full Django suite on `main` was red from other sessions' commits, and seven sessions whose code was already live showed as failed in Hub because their merge gate could not go green.
- The support ticket to Contabo went out from Alexey's account signed as Orin. The rule is now in the email skill (bots-management `721f9a42`).
- Restarting two failed intakes, I took the first hit of a search by id prefix and started sessions on two unrelated intakes. They ran 50 seconds and changed nothing. The rule is in the Hub commands reference (bots-management `6518dfdf`).

### 9.7 What I would keep from this

1. Log where a request spends its time before optimising anything. Statement counts on the primary, CPU and cache calls per request turned every later question into a query.
2. Check each fix with your own before and after numbers. Several fixes that passed their tests and their review did nothing in production, because they covered the minority case.
3. Run a fixed-work canary on every host. Without it, "the site is slow" and "the host is slow" look the same from inside the application, and a provider problem sends you optimising routes.
4. Count the cost of a release. With agents pushing all day, a release that re-renders the site and empties the caches is a performance problem by itself.
5. Measure from where the visitors and the crawlers are. Six cheap VMs for ten minutes showed that Asia-Pacific was served from Europe and the US, which no log on our side would have shown.
6. A global cache invalidation needs a counter in the log. Two models wiped the cache hundreds of times an hour for days and nothing alerted.

## 10. Sources

### Migration Log Bundle (`dtc-site-migration-log-bundle.tar.gz`, fetched from Hetzner `~/tmp/agent-reports/dtc-site-migration-log/`)
- `bundle/00-README.md`, `bundle/01-chronological-raw-log.md`
- `bundle/grok/grok-migration-messages.md` (5,472 lines, Grok Bot exports 2026-10-10 → 2026-12-07)
- `bundle/hub/intakes-index.tsv` (214 intakes) & `bundle/hub/intakes-dump.md` (4,296 lines, ~83 migration intakes)
- `bundle/git/website-git-log.tsv` (1,315 commits, 2026-09-19 → 2026-12-07)
- `bundle/win35/win35-sessions.tsv` (1,189 Hub sessions on `DESKTOP-FP4OP26`)
- `bundle/reports/`: `2026-11-09-site-migration-plan.md`, `2026-11-15-dtc-migration-orchestration.md`, `2026-11-15-dtc-site-migration-status.md`, `2026-11-16-cmp-website-drift.md`, `2026-11-16-website-migration-all-in-main.md`, `2026-11-20-dtc-site-certificates.md`, `2026-11-23-dtc-cutover-runbook.md`, `2026-11-23-dtc-migration-remaining.md`, `2026-11-25-dtc-authoring-cutover.md`, `2026-11-25-dtc-cutover-checklist.md`, `2026-11-25-dtc-new-site-seo-audit.md`, `2026-11-25-dtc-site-migration-status.md`, `2026-12-05-dtc-cutover-readiness.md`, `2026-12-07-seo-http-3xx-robots-live-proof.txt`, `old-url-check-2026-12-06/`, `prod-outage-2026-12-07/`, `site-speed/*`
- `bundle/website-repo/_docs/`: `migration-checklist.md`, `runbooks/phase2-courses-cutover.md`, `runbooks/production-hosting-and-dns-migration.md`, `specs/09-migration-rollout-roadmap.md`
- `bundle/bots-management/dtc-website-migration-README.md`

- Grok Bot chat logs (Developer, Marketer, Orin), 20 Nov – 7 Dec 2026: Marketer read with the transcript tools; Developer and Orin from the Grok Bot search index (`/home/box/agent-data/search-index.db` on the Grok box), the same source as `bundle/grok/grok-migration-messages.md`.
- bots-management `context/research/`: `openaeo-academy-2026-12/`, `openaeo-dtc-2026-12/`, `openaeo-weekly/`, `domain-rating-2026-12-06/`, `seo-cannibalization-2026-12/`, `seo-monitoring/`

### Win35-Local Logs, Worktrees & Repositories Inspected
- `C:\Users\User\work\dtc-site-cutover-live\` (`cutover-proof.md`, `final-cutover-proof.md`, `apex-readback.md` — DataOps KB & 31-template cutover proof)
- `C:\Users\User\git\dtc-website\.tmp\2026-12-04-cmp-website-parity-audit.md` (Dec 4 pre-cutover CMP parity audit & live S3 proof)
- `C:\Users\User\git\dtc-website` git `HEAD` (`_docs/runbooks/zero-downtime-deploys.md`, `_docs/runbooks/seo-cutover.md`) and `.local\hub2-output\` session records

## 11. Open Questions / Uncertain Points

- Pre-July 2026 registration history (uncertain): Alexey expected 150–200k total course registrations (`grok` `msg#164690`), whereas CMP held 44,564+ registrations (since July 2026) and 29,649+ enrollments (2024–2026). Whether pre-July 2026 Google Forms / Mailchimp registration archives will be imported into `DataTalksClub/website` is unconfirmed in the logs.
- 20 post-fork CMP parity gaps & GenMedia referral bonuses (open): The Dec 4 audit (`15779627`) logged 20 feature gaps vs CMP (including `#522–#525`), and GenMedia referral-bonus reconciliation (`59191401`, 75 positive balances / 4 score gaps) was prepared on branch `c5b04ab5` but held from `main`/prod.
- `llm-zoomcamp` webhook live sync & SEO Phase 1 deploy verification (open): Repointing `COURSE_REPOSITORY_WEBHOOK_URL` (`e43a0cd7`) returned HTTP 202, but `llm-zoomcamp` live homework sync was unconfirmed; SEO cannibalization Phase 1 (`2e866577`, 17 cohort 301s + 54 dead-URL 301s) landed on `main` but was blocked on the Dec 7 Coolify 422 deploy bug (`63728db6`, later fixed by `5d22cce3`) and still needs post-deploy verification.
- Site-speed work after Dec 7 (see §9): the database move is paused by Alexey, the reply to Contabo about the slow host node has not been sent, and the round 2 sessions were still running on the evening of Dec 9. Earlier state of this item follows.
- Site-speed Round 2 & structural DB topology (in progress): Roughly half of the 25-item Dec 7 speed plan (including BYTEA banners → S3 `1d456396`, PgBouncer/co-located Postgres `84d6231c`, Gunicorn rebalance `88992490`, and CloudFront leftovers `534e270c`) remained actively running at the time of this snapshot.
- Weekly #304 send duration discrepancy (uncertain): Developer reported ~1 hour at 37/s (`grok` `msg#202411`), while Orin reported ">20 hours" (`grok` `msg#105015`), likely conflating total wall-clock retries or a different campaign.
- Residual `_people/` authoring exception: 460 people profiles still sync from `datatalksclub.github.io` (`dtc-main-site`) as an interim exception until moved into `DataTalksClub/content` or DB-native authoring [`reports/2026-11-25-dtc-authoring-cutover.md`].

## Inbox Sources

[^1]: [20261207_204129_alexey_msg1796676089.md](../../inbox/used/20261207_204129_alexey_msg1796676089.md)
