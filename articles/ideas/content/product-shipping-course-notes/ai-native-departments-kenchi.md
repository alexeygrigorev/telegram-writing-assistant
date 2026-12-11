---
title: "AI Native Departments: Zero to $80M with Three People and a Fleet of Agents"
created: 2026-12-11
updated: 2026-12-11
tags: [course, product-shipping, ai-agents]
status: draft
---

## Context

Kenchi is a former mobile games founder who built a new AI-powered consumer app called Hey with just two co-founders. The app targets women 24+ with narrative fiction and reached an approximately $70-80M gross annual run rate within seven months. The interview is from The Startup Ideas podcast, hosted by Greg. Kenchi lives in Vancouver and did not raise venture capital.

## The Company Structure: Nine Virtual Departments

The company runs on nine AI agent departments, all on cloud servers. The three founders interact with agents through Slack, one channel per department, one thread per task.

The departments:

- Customer support (fully automated)
- Product performance (fully automated) - analyzes product metrics
- Creative ops - makes and tests ad creatives, generates about 3,000 ads per month
- Chat QA - product quality assurance
- Marketing ops - runs marketing campaigns
- UGC ops - runs UGC campaigns and manages influencers
- SEO ops - search engine optimization and app store optimization
- LLM ops - monitors all LLM providers for quality, cost, and latency (P50 and P90)
- Agent new agent - an agent whose only job is to build new departments

## How New Departments Are Created

The creation process starts with an interview. This was inspired by Claude Code's interview loop pattern.

The process: go into the Slack channel called "new agent," describe the job, and the agent interviews you. It figures out whether to extend an existing department or create a new one. It asks about nine categories:

- Identity and mission
- Responsibilities (concrete tasks)
- Data sources, tools, and dependencies
- Decision-making rules
- Guard rails (can it publish externally, or should output stay as drafts?)
- Scope of tasks to handle via Slack
- Scheduled loops and repeating tasks
- Success metrics
- Self-improvement rules

At the end of the interview, a spec is generated, a new Slack channel is created, and the founders get invited. The new department is ready to go.

## Autonomy and Trust: The Progression

Every department starts almost semi-manual with many human gates. Through the self-improvement loop and feedback, they slowly get better.

The progression for creative ops as an example: at first, Kenchi manually reviewed every idea, then the ad script, then the generated ad assets, then the final ad. Now everything is automated except the go/no-go decision to launch a campaign.

Customer support and product performance are now completely automated. The level of autonomy depends on how much trust the team has built in each department.

The general rule: departments that publish externally or spend money still require human approval. The team may eventually increase the autonomous budget threshold.

The host frames this as an X-Y axis of trust versus autonomy. Founders become creative directors for agent departments.

## Giving Good Feedback

In the beginning, all outcomes were terrible. The team kept giving feedback and the work improved.

The approach to feedback: do not tell the agent what is wrong and what to do. Tell it why it is wrong and the higher-level principles that matter to you. This is the same as managing a real employee.

By roughly the sixth iteration, work starts to look passable. By the twentieth iteration, the agent is better than what a human could do at narrow tasks.

Example: Kenchi's previous company had 15-20 customer support agents and prided itself on support quality. The virtual customer support department now outperforms that entire team, fully autonomously.

## Anatomy of an Agent Department

Each agent department has five primitives:

- Skills - what the agent can do
- Memory - stored knowledge that improves over time
- Self-improvement loop - learns from feedback
- Configurable model - different models for different tasks (Gemini Neon/Argon for writing, Opus 5.5 and Fable for other tasks)
- Scheduled jobs - repeatable tasks or loops

## Memory Architecture

Each department stores thousands of markdown files in git, organized into three categories:

1. Facts that must be loaded on every run
2. A logbook of what was already done (history and state)
3. Lessons and rules (what went wrong, what feedback was given, what was learned)

A small local embedding model embeds these files into a Postgres database for search. Before every decision or task, the agent asks "what do I know about this?" and loads a relevant subset of those three types of files. This keeps context small per request.

The team used Gbrain (by Garry Tan) as inspiration for their memory system. Gbrain was appealing because their agents were already writing lots of markdown files, and the meta at the time was using Obsidian over markdown files. They told Claude about their structure, pointed it at the Gbrain repo, and had it build a memory system in about half a day.

As underlying models improve, the team strips away more framework complexity. The focus shifts from memory management to organizational design: how to work with agents and make sure they have the right information for each task.

## Cross-Department Communication

All departments share a company brain on the cloud. Departments talk to each other. For example, the marketing department constantly talks to customer support and creative ops to make better campaigns.

Sometimes departments argue when they look at different sources of information. The founders resolve this by declaring which source is authoritative.

## Cloud Infrastructure

The agents run on cloud servers (Render and AWS). The architecture:

- A dispatcher checks Slack every 10 seconds
- A pool of cloud workers, all identical replicated environments
- When a message comes in, the dispatcher finds a free worker slot and assigns the task
- Each department has its own setup script in a git repo, so every worker is identical
- Git worktree per task enables parallel work
- Workloads can scale up to hundreds of agents when needed

Why cloud: agents work overnight, no laptops falling asleep, multiplayer (multiple people can give feedback), and redundant workers handle concurrent tasks.

## Costs

Running all nine departments with frontier models (GPT Astra, Gemini Neon/Argon, Opus 5.5, Fable) costs about $1,700 per day.

That is roughly equivalent to three entry-level full-time employees (fully loaded with healthcare and time off). But the team estimates the output equals about 60 full-time employees.

The cost only makes sense at scale. Do not spend $1,700 a day when making $17 a day in revenue. In the beginning, a Claude Ultra subscription is enough. The API costs come when you need to generate thousands of ads and handle thousands of support requests daily.

## The Product: Hey

Hey is a narrative fiction app for women. It presents as a Tinder-like swipe interface where users swipe to chat with different fictional characters. As they chat, characters reveal secrets, lore, and storyline.

The target demographic: women 24 and above. The number one ICP is "the caretaker" - a mom in her early 30s who just put the kids to bed and has 30 minutes of free time before sleep.

The content style: fanfic, Wattpad-coded, romance-coded. Stories involve fictional characters like "the European heir banished from his family for falling in love with a commoner."

Background: Kenchi spent 13 years building mobile games for women. His previous company's top-grossing games had 70% female players. This deep domain expertise informed the product direction.

Before AI, narrative games required teams of 300-1,000 writers to produce branching storylines. AI made it possible to generate free-form conversational narratives without a massive writing team. The product could not have existed 5 years ago at its current quality.

Revenue verification: Sensor Tower (the mobile intelligence platform) shows approximately $70M gross annual run rate over the last 30 days, net of Apple's 30% cut.

## Domain Expertise Is the Differentiator

AI is good at micro-optimization, execution, and hill climbing. It still needs a source of creative entropy, which comes from the founder's taste, judgment, and deep domain expertise.

These tools are amplifiers. You cannot just say "make me a million dollars" and expect it to work. You need a strong opinionated belief about where you can win, and the AI amplifies your capabilities.

The question to ask yourself: what are you really good at that sets you apart from other entrepreneurs? Then apply the AI leverage to that.

## Two Conditions for a Winning AI-Native Product

1. Find an underserved audience that you understand intimately. The host gives older adults as an example of a criminally underserved market for digital products. When building for older adults, do not position around aging - they feel young and want products that reflect that.

2. Identify what AI has unlocked that was not possible 12 months ago. Hey is an example: infinite conversational narrative content at quality that did not exist before.

Combine both: underserved audience you understand + new capability AI unlocked = build agent departments to serve them.

## Distribution Strategy

Kenchi's background is mobile gaming, one of the most competitive markets for distribution. The company runs performance user acquisition through paid ads.

A large portion of their nine departments is dedicated to distribution (creative ops, marketing ops, UGC ops, SEO ops).

Top mobile game studios test 3,000-5,000 video ad creatives per month using entire buildings of people making ads. With three people and agent departments, Kenchi's team launches about 3,000 creatives per month, matching the output of a 500-person studio.

The ROAS (return on ad spend) was strong because the product was novel for the target audience, so they could scale ad spend aggressively.

## Getting Started with Distribution

Kenchi's advice for a friend starting from scratch:

1. Go to Meta Ad Library and search for competitors and adjacent categories in your niche
2. Find ads that are running and study them
3. Feed those ads to your agent and ask: why do these work, and how can I create similar ones?
4. Set up a panel of AI judges that model the mind of your core ICP
5. Have the judges rate the generated ads
6. Create ads, test them, give feedback, iterate

The models know enough about distribution to get you started. They can set up campaign structure and manage campaigns. But you still need an eye for what creatives will speak to your audience.

For people without marketing expertise: point your agent at relevant podcast episodes, marketing books (David Ogilvy's fundamentals still apply), and content about your niche. Build loops that find ads in your niche, create new ads in a similar style, and rate them with an eval.

## Final Takeaway

Kenchi's parting message: realize how simple this can all be. Point Claude at a structure, add a self-improvement loop, and it will amplify whatever you do.

## Sources

[^1]: [YouTube: AI Native Departments - Zero to $80M](https://youtu.be/oYPrhYiPaMY)
