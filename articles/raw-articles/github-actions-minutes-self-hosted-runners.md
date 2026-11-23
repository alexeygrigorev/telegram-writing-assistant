---
title: "GitHub Actions Minutes Ran Out, So We're Putting Runners on a Contabo VPS"
created: 2026-11-23
updated: 2026-11-23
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

## The plan

We will put organization-level self-hosted runners on that VPS and switch the workflows over through PRs for dataops, relay, aws-infra, and the website. Fork PRs will never run on the self-hosted runners. The server will be added to the existing Contabo network.

This is in progress (Hub session 389e3b94, Claude Opus, medium effort).

## Sources

[^1]: [20261123_104222_AlexeyDTC_msg5064_photo.md](../../inbox/used/20261123_104222_AlexeyDTC_msg5064_photo.md)
