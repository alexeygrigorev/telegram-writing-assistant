---
title: "GitHub Actions Minutes Ran Out, So We're Putting Runners on a Contabo VPS"
created: 2026-11-23
updated: 2026-12-09
tags: [github-actions, ci, contabo, self-hosted-runners, datatalksclub]
status: draft
---

# GitHub Actions Minutes Ran Out, So We're Putting Runners on a Contabo VPS

On 23 November 2026 we hit the GitHub Actions minutes limit, CI for DataTalksClub stopped, and I decided not to pay GitHub for more minutes. Instead we are putting self-hosted runners on a new Contabo VPS.

## The limit

GitHub sent an alert that the alexeygrigorev account has used 100% of the 2,000 Actions minutes included this billing cycle (2,000 min used / 2,000 min included). Usage resets on 1 December 2026. Additional usage would be billed unless a $0 budget is set, which blocks further usage until the reset[^1].

<figure>
  <img src="../../assets/images/github-actions-minutes-self-hosted-runners/github-actions-usage-100-percent.jpg" alt="GitHub Actions Usage alert: You have used 100% of the Actions minutes included for the alexeygrigorev account. The plan includes 2,000 Actions minutes per month at no extra cost, 2,000 min used / 2,000 min included, usage resets in 9 days on December 01, 2026, with a Manage budgets button">
  <figcaption>GitHub Actions usage alert - 100% of the 2,000 included minutes used on the alexeygrigorev account, reset on 1 December 2026</figcaption>
  <!-- Screenshot Alexey sent to the writing assistant Telegram bot on 23 November 2026 -->
</figure>

At the same time, CI for the DataTalksClub organization was blocked. Jobs on aws-infra PR #170 failed to start with a payments failed / spending limit error. dataops and relay PRs could not get green CI. Orin's KB publish run 45148045531 was also blocked.

## The two private repos

Most of the minutes went to two private repos: aws-infra (about 1,321 minutes) and dataops-knowledge (about 1,010 minutes). Public repos don't count toward the limit.

aws-infra runs a Terraform check on 14 folders for every commit of every pull request. Each job takes about 10 seconds, but GitHub rounds every job up to a full minute. dataops-knowledge has the same problem: several short jobs on every push and pull request, plus a daily cron job. And agents push a lot of commits.

<figure>
  <img src="../../assets/images/github-actions-minutes-self-hosted-runners/minutes-by-repo.svg" alt="Bar chart of billed Actions minutes by private repo for November 1 to 23, 2026: aws-infra 1,321 minutes, dataops-knowledge 1,010, slack-mod-app 29, slack-moderation 20. About 2,380 in total against 2,000 included">
  <figcaption>Two private repos used almost all of the minutes</figcaption>
</figure>

## Not paying GitHub

I do not want to pay GitHub for extra Actions minutes.

Self-hosted runners are free, according to [GitHub's billing documentation](https://docs.github.com/en/actions/concepts/billing-and-usage). They do not consume the included hosted minutes. GitHub had planned a $0.002 per minute platform charge for self-hosted runners starting 1 March 2026, but [that change was postponed](https://github.blog/changelog/2025-12-16-coming-soon-simpler-pricing-and-a-better-experience-for-github-actions/) and no new date was announced.

## The server

I bought a Contabo Cloud VPS Plus 2 for 24 months, at the Black Friday price:

- 2 vCPU, 4 GB RAM, 75 GB NVMe, EU, Ubuntu 24.04
- €172.80 net / €205.68 gross, €8.57 per month gross
- Order 306771
- Only the first month was charged today

During checkout a stale cart showed 18 vCPU and 96 GB RAM at the same price. That was a glitch. A rebuilt cart showed the real Plus 2 specs, which also match Contabo's public plan page.

## The runners

The first fix, on the same day, was runners on my Hetzner server for the two private repos. Those runners belong to a single repo each, so no other repo can use them. We also added cancel-in-progress to the Terraform check, so a new commit cancels the old run.

Then the Contabo server took over. Now it runs 23 GitHub Actions runners for 22 repos. Fork pull requests never run on them.

There's also a monitor that checks the runners every 5 minutes and restarts the ones that stopped. If a runner stays down or jobs wait in the queue for too long, it sends an alert. Each runner also has a memory limit, and a cleanup job removes old checkouts and Docker images every 6 hours.

<figure>
  <img src="../../assets/images/github-actions-minutes-self-hosted-runners/runners.svg" alt="Diagram: GitHub Actions sends jobs to self-hosted runners on the CI server (23 runners for 22 repos), the production Contabo servers (15 runners for 6 repos) and Hetzner (9 runners for 5 repos). A runner monitor checks all three every 5 minutes and sends an alert when a runner is down or the queue is stuck">
  <figcaption>Where the CI jobs run now</figcaption>
</figure>

## The projects that moved

Private repos, where the minutes actually went:

- aws-infra
- dataops-knowledge
- slack-mod-app and slack-moderation
- ai-buildcamp-course, content and workshops-content from AI Shipping Labs

Public repos:

- The AI Shipping Labs website and banner-generator
- agent-hub and aisl-click
- course-management-platform, dapier, dataops, relay, auth and au-tomator-lambda
- datatalksclub.github.io, faq-assistant, dataqna and podwiki

The DataTalks.Club website has a runner too, but its workflows still run on GitHub's machines.

Some busy repos also got extra runners on the two production Contabo servers and on Hetzner. These are the AI Shipping Labs website, agent-hub and dataops, plus dataops-knowledge, course-management-platform and aws-infra.

## The effect

CI got slower after the move.

These are median run times of successful runs, November 1-22 on GitHub's machines against November 24-28 on our runners:

- AI Shipping Labs website, CI: from 94 to 169 minutes
- AI Shipping Labs website, dev deploy: from 25 to 87 minutes
- AI Shipping Labs website, scheduled Playwright tests: from 10 to 102 minutes
- agent-hub, Python host tests: from 11 to 47 minutes
- agent-hub, Hub 2.0 checks: from 7 to 32 minutes
- agent-hub, production deploy: from 7 to 43 minutes
- dapier, CI and deploy: from 8 to 14 minutes
- course-management-platform, deploy: from 7 to 12 minutes
- banner-generator, deploy: from 2 to 5 minutes

<figure>
  <img src="../../assets/images/github-actions-minutes-self-hosted-runners/run-times.svg" alt="Dot chart of median CI run times before and after the move. AI Shipping Labs website CI 94 to 169 minutes, dev deploy 25 to 87, Playwright 10 to 102; agent-hub Python host tests 11 to 47, production deploy 7 to 43, Hub 2.0 checks 7 to 32; dapier 8 to 14; course-management-platform deploy 7 to 12; banner-generator deploy 2 to 5">
  <figcaption>Median run times on GitHub's machines (November 1-22) and on our runners (November 24-28)</figcaption>
</figure>

<!-- Measured 2026-11-28 from the GitHub Actions API: run time = updated_at - run_started_at of successful runs; queue = job started_at - created_at, up to 40 sampled runs per repo and period. After-period samples are small for some workflows -->

Small repos with one or two jobs per run didn't change much: relay, au-tomator-lambda and the Slack repos take about the same time.

The jobs themselves aren't slower. A job on the AI Shipping Labs website ran for 2.5 minutes on GitHub (median) and runs for 1.8 minutes now. The extra time is waiting in the queue.

Before, a job started within seconds. Now the median wait is 20 minutes for the AI Shipping Labs website, 8 minutes for dataops and 6 minutes for dapier. One in ten website jobs waits more than an hour and a half.

GitHub starts all jobs of a run at the same time on separate machines. A repo with one runner runs them one after another, and a 2 vCPU server can't run many of them at the same time anyway.

<figure>
  <img src="../../assets/images/github-actions-minutes-self-hosted-runners/queue.svg" alt="Illustration with five 2-minute jobs. On GitHub's machines all five start together and the run finishes after 2 minutes. On one runner they run one after another, each waiting for the previous one, and the run finishes after 10 minutes">
  <figcaption>The same jobs, run in parallel on GitHub and one after another on one runner</figcaption>
</figure>

And most of these repos are public. On GitHub's machines, their CI was free and didn't count toward the 2,000 minutes. Only the private repos needed to move. The public ones got slower without saving anything.

## December: DataTalksClub account hit the limit too

On 9 December 2026, the DataTalksClub organization account also used 100% of its 2,000 included Actions minutes. Only nine days into the billing cycle[^2].

<figure>
  <img src="../../assets/images/github-actions-minutes-self-hosted-runners/datatalksclub-actions-usage-100-percent.jpg" alt="GitHub Actions Usage alert: You have used 100% of the Actions minutes included for the DataTalksClub account. 2,000 min used / 2,000 min included">
  <figcaption>DataTalksClub hit 100% of included Actions minutes on 9 December, only nine days into the cycle</figcaption>
  <!-- Screenshot sent to the writing assistant Telegram bot on 9 December 2026 -->
</figure>

The alexeygrigorev account lasted until day 23 in November. The DataTalksClub account ran out by day 9 in December. GitHub may have reduced the effective free tier, or the agents are pushing more commits than before.

## Sources

[^1]: [20261123_104222_AlexeyDTC_msg5064_photo.md](../../inbox/used/20261123_104222_AlexeyDTC_msg5064_photo.md)
[^2]: [20261209_223055_AlexeyDTC_msg5147_photo.md](../../inbox/used/20261209_223055_AlexeyDTC_msg5147_photo.md)
