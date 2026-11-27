---
title: "The SaaS Tools I Replaced with My Own"
created: 2026-11-27
updated: 2026-11-27
tags: [saas, automation, agents, datatalks-club, infrastructure, costs]
status: draft
---



For years, I ran DataTalks.Club on a stack of SaaS subscriptions. In 2026 I replaced six of them with small tools of my own, built with coding agents.

Together, those subscriptions cost me roughly €9.5k per year. The replacements cost about €1,600-1,750 per year to run. So I save around €7,700-7,900 per year, and most of it comes from MailChimp.

Part of the saving goes back into AI. I pay for six AI subscriptions, and the agents running on them built these tools. So the money I used to spend on SaaS now partly pays for them.

These are the six AI subscriptions:

- Claude
- Codex
- Grok
- Gemini
- Z.ai
- OpenCode Go

Here's what I paid for each tool:

| Service | Price |
| --- | --- |
| MailChimp | €700 per month |
| Zapier | $40 per month |
| Airtable | $240 per year |
| Slido | €180 per year |
| Calendly | $144 per year |
| DocuSign | €96 per year |

In total, roughly €9.5k per year.

I also moved off Trello and Dropbox. I didn't pay for either of them, so they aren't in the table, and I describe them at the end.

Most of the replacements look the same inside. They're Python apps on AWS serverless (Lambda, API Gateway, DynamoDB, SQS). Each one has an admin side behind a shared DataTalks.Club login. And each one has an API, so agents and scripts can use them instead of clicking through a UI.

## Airtable

I used Airtable for three things:

1. Collecting registrations for the course management platform. All course registration forms ran on Airtable, and course announcements linked to them
2. My internal CRM for sponsors, companies, deals and podcast guests
3. Managing the website content. I entered people profiles, book of the week, events and podcast episodes in Airtable. A daily script pulled the records, generated the website pages and marked them as "Done"

Airtable is an easy way to create a form and then pull the data from it programmatically. That's why I used it. But everything went through Airtable, and integrating with it was a lot of pain.

With agents, the easy forms stopped being an advantage. I can connect any custom database quickly. When I need a new form, I ask AI to create it in my app, and 20 minutes later I have it. It's already connected to the right data, with no sync script in between. So there's no need for Airtable anymore.

It's also more integrated for the people who register. The form is part of the course platform. Someone who's already signed in doesn't need to type their email or details again, so registering for the next course takes a few clicks.

<figure>
  <img src="../../assets/images/replacing-saas-tools/cmp-registration-form.png" alt="Course registration form in the course management platform, dark theme, with the Email field pre-filled from the signed-in account ('Using your account email. Log out to use a different email address'), and fields for Name, Company name, Country, Role, and Role and experience">
  <figcaption>Registration for Data Engineering Zoomcamp at courses.datatalks.club/register/de-zoomcamp/ - a form inside the course platform instead of an Airtable form. For signed-in users the email comes from their account</figcaption>
</figure>

I moved things off Airtable one part at a time:

1. Registration moved into the [course management platform](https://github.com/DataTalksClub/course-management-platform) in June 2026
2. The CRM moved into [DataOps](https://github.com/DataTalksClub/dataops), my operations portal, in October 2026. It imported companies, deals and podcast episodes from Airtable, merging duplicates by domain and email
3. Website content moved into DataOps too. Since October 2026, the website pages are generated from the DataOps API, and the old Airtable import is gone

I cancelled the Airtable subscription. One form is still there: the Slack invite form. The free plan is enough for it, and I'll replace it soon too.

Registration in the course platform now does more than an Airtable form could:

- Staff approve or reject applicants, and an approved applicant is enrolled even if they create their account later
- People have to confirm their email. The form checks the domain, sends two reminders, and the registration expires after 7 days
- Newsletter consent is part of the form, and approved registrants get a personal invite link
- After registering, people see up to three other courses and can sign up for them in one click
- I see where each registration came from through UTM and referrer tracking
- Staff get one daily digest instead of an email for each registration

The website generator is also stricter than the old import. I run one command per page, like `python scripts/dataops.py podcast <episode>`. It never commits anything, so I review the diff, build the site and push myself. It refuses to overwrite an existing page, and it won't link to a speaker who doesn't have a profile yet.

## MailChimp

MailChimp sent the DataTalks.Club weekly newsletter. That's around 130,000 subscribers and one send every Monday at 10:00 Berlin time, so 5-7 sends per month.

It was by far my most expensive subscription. I paid around €700 per month, about €13,600 over 19 months in 2025-2026.

I replaced it with [Relay](https://github.com/DataTalksClub/relay). It started in May 2026 as DataMailer, a small email service on top of Amazon Simple Email Service (SES). Emails already worked in AI Shipping Labs, and I wanted the course management platform to use the same logic. So I moved it into a separate service.

Relay now runs email and background jobs for all DataTalks.Club services. A client app calls the HTTP API, gets a task ID and checks the status later. The client apps don't need their own worker.

I moved the emails over one step at a time:

- First, the course management platform emails
- Then the AI Shipping Labs emails
- And finally the weekly newsletter

The last two newsletters, #303 on 16 November and #304 on 23 November, went out through Relay.

<figure>
  <img src="../../assets/images/replacing-saas-tools/relay-newsletter-304.png" alt="DataTalks.Club Weekly #304 from November 23, 2026 in a Gmail inbox, with the subject 'Product Shipping with AI: from idea to real users', an Unsubscribe link next to the sender, the DTC logo, a short summary of the week and a sponsored block">
  <figcaption>DataTalks.Club Weekly #304, sent on 23 November 2026 through Relay instead of MailChimp</figcaption>
</figure>

The newsletter was the risky part, because I didn't want anyone to get the same email twice.

So the migration runs both providers in parallel:

- Every subscriber gets a stable bucket from 0 to 99, computed from a hash of their email
- One MailChimp tag, `delivery-relay`, marks who goes through Relay. The MailChimp campaign excludes that tag
- The Relay share grows through 5%, 10%, 25%, 50%, 75% and 100%. The first step is roughly 6,500 subscribers
- Before each send, the MailChimp and Relay recipient counts have to add up to the whole audience
- A stage only advances if hard bounces stay below 2% and complaints stay well below 0.1%
- MailChimp sending stops only after at least one successful send to 100% of the list through Relay

The bucket is just a hash of the email:

```python
def migration_bucket(email):
    ...
    return int(digest[:8], 16) % 100
```

Relay also does things I never had in MailChimp:

- One contact with separate consent per product. The same person can be on the newsletter, a course list and AI Shipping Labs. In MailChimp, separate audiences meant I stored and paid for that person twice
- Nested lists for courses. A list like `ml-zoomcamp-2026:@e:@homework:homework-1` sits inside the course list, and adding someone to it adds them to every parent
- An API for code. Every request includes an idempotency key, so a script that crashes halfway can safely run again
- Background jobs. Relay runs webhook calls with retries, long jobs and cron schedules, so my Django projects don't need their own workers
- Delivery events in my apps. The course platform and AI Shipping Labs learn about bounces and unsubscribes for each message
- Inbound mail. Mail to my addresses goes to Relay, spam gets blocked before it's stored, and messages can trigger Dapier workflows
- A CLI. An agent can pipe its output into an email with `relay`, attachments included
- Deliverability data I own: DMARC reports, a monthly DKIM check and alerts when SES events are late

I didn't need a drag-and-drop editor, automations, A/B testing or landing pages, so Relay doesn't have them. My emails are versioned templates in Markdown.

## Slido

I used Slido for Q&A during events, podcasts and course launch streams. For events without a Luma page, the Slido link went straight into the announcement.

Around September, I got an email from the Slido team saying that my subscription would be renewed. I thought, "It's just a page with a QR code and a list of questions". One hour later I had a replacement. It was the easiest service to replace.

The replacement is [DataQnA](https://github.com/DataTalksClub/dataqna), a self-hosted Slido clone running serverless on AWS at qna.dtcdev.click. Attendees join a room by link or QR code, ask questions and upvote each other's. I answer the top-ranked ones from a presentation view that I share on stream.

So it's a 100% clone of the Slido Q&A, with extra features and better integration on top.

<figure>
  <img src="../../assets/images/replacing-saas-tools/dataqna-office-hours.png" alt="YouTube stream 'Production AI Agents for Generative Media: Office Hours Week 2' showing the DataQnA presentation view: a QR code and the join link qna.dtcdev.click/r/production-ai-agents-for-generative-media on the left, and a list of attendee questions ranked by upvotes on the right, each with answer buttons. A 'Marked answered - Undo' toast is visible, with '+5 more in the queue' and a footer with Undo, Spotlight, QR code, Dark and Fullscreen controls. Alexey's webcam is in the corner">
  <figcaption>DataQnA during office hours for the Production AI Agents for Generative Media course - the room link and QR code stay on screen, questions are sorted by upvotes, and "answered" can be undone</figcaption>
</figure>

Two decisions made it simpler than Slido:

- There's no join code. Slido needs one so participants can find the room. In DataQnA the link is the room
- I can create and run every room through a REST API, so recurring events are scripted rather than clicked

I didn't need live polls, quizzes, word clouds and gamification, so I didn't clone them. I only needed the Q&A part.

These are the extras that Slido didn't have:

- A permanent `/live` link that always opens the room that's live right now. I put it once into a podcast description or a course syllabus and never update it
- Rooms created by scripts. A script can create one room per podcast episode weeks ahead, and each room closes automatically after the stream. The API returns the public link and a QR code
- Co-host codes instead of accounts. A guest host gets a passcode for one room, with no email and no account
- A presentation view made for the projector, with undo on "answered" and a big QR code while the room is still empty
- Data I control. Each room has its own retention period, there's no tracking, and IP addresses are stored only as hashes for rate limiting
- Questions are capped at 234 characters, so every question fits on one card
- Lower hosting costs. DataQnA is serverless, so I pay for actual usage instead of a yearly plan. Its database costs about $0.10 per month

A day after the first version, I removed a moderation queue, join codes and exports. I moderate by deleting a question after the fact.

## Zapier

I used Zapier a lot for automating many parts of DataTalks.Club operations. But they charge per run, so I'd quickly hit my plan limits and had to scale many automations down. Still, it was quite convenient.

I used it for:

- Reposting new YouTube videos to the announcements channel
- A /todo command in my Telegram group that posted a task into a TODO spreadsheet
- Multiple invoice automations that saved invoices to Dropbox for my bookkeeping reports

I tried to replace Zapier multiple times, but with no luck. At some point I tried n8n. It was good, but self-hosting it would cost around $30 per month, so it didn't make much sense.

That changed in July 2026, when I started building my own automation tool with coding agents.

It's called [Dapier](https://github.com/DataTalksClub/dapier), and it runs on AWS serverless. Connectors turn external events into a common format, YAML workflows match those events, and actions call webhooks or my other tools. YouTube videos come in through push notifications, and emails come in through Relay.

<figure>
  <img src="../../assets/images/replacing-saas-tools/dapier-workflows.png" alt="Dapier Workflows page listing published workflows with their apps, latest run and an On toggle - for example 'Zoom → Upload to S3, hub session', 'Email to agents → Hub session', 'Render finished invoice → DataOps, upload to Dropbox', 'Email to invoice → Merge PDFs, DataOps +2 more' and 'Drive file created → Upload to S3'. Tabs for Workflows, Schedules, Hooks and Polls, with Import YAML and Export all buttons">
  <figcaption>The Dapier workflow list - each workflow is named after its trigger and actions, and can be imported and exported as YAML</figcaption>
</figure>

Workflows are YAML files, and I save one with `dapier workflows save file.yaml` and publish it with `dapier workflows publish`.

This small workflow calls a webhook when a new file appears in Dropbox:

```yaml
id: new-dropbox-pdf
enabled: true
actions:
  - type: webhook
    url: https://example.com/hooks/new-file
    secret_id: dapier/webhooks/example
    timeout_seconds: 10
trigger:
  connector: dropbox
  event: file.created
```

There's also a visual designer for the same workflows:

<figure>
  <img src="../../assets/images/replacing-saas-tools/dapier-email-to-invoice.png" alt="Dapier workflow designer for 'Email to invoice → Merge PDFs, DataOps +2 more' in Canvas mode. The flow starts with 'Email arrives' (route equals invoice), then a Python code step, then an IF/ELSE condition on has_attachment, branching to a Date/time step and another Python code step. The side panel shows the email trigger and sample fields such as trigger.from, trigger.subject, trigger.s3 and trigger.dkim_signatures. Buttons for Duplicate, Test run, Publish draft and Revert, and a Canvas/YAML switch">
  <figcaption>The invoice workflow in the Dapier designer - an email trigger, Python code steps and a condition. The same workflow can be edited as YAML</figcaption>
</figure>

All my Zapier automations now run through Dapier. The /todo command and the invoice automations changed on the way. With Zapier they wrote rows into a Google spreadsheet. Now they create tasks in my task tracker in DataOps. I cancelled Zapier.

Telegram shows the difference best. Zapier has a basic Telegram integration, but my workflows need more than "new message" and "send message".

With Dapier, my Telegram workflows can do this:

- Taps on inline buttons come in as their own event
- Messages can go into a specific forum topic
- The bot can keep a message at the top of the chat. A scheduled workflow for our Berlin breakfast meetups posts the message, fixes it at the top and removes the old one from there
- One workflow can start from both email and Telegram. The todo intake takes tasks from an email address and from three Telegram triggers

I also use Dapier for things I never did with Zapier:

- Sending emails. A workflow can send email directly, so notifications and reports don't need a separate service
- Ad-hoc automation from the terminal. Dapier holds all my tokens for Google, Slack, Zoom, Dropbox and Typefully. So its CLI gives me one way to reach all those services. When I or an agent need a one-off script, there's no new OAuth app to set up and no token to paste anywhere. I exported all my Typefully posts for this article that way

A few more things Zapier didn't have:

- A shared token broker. My other tools ask Dapier for short-lived tokens. The scheduler gets calendar and Zoom access this way, and DataOps gets Google Sheets and Dropbox
- Coding agents as a step. A workflow can start a headless agent session, and the result comes back as an event or an email
- LLM steps. An LLM can pick a branch or extract structured data, and Dapier tracks what those calls cost
- Email addresses from workflows. Publishing an email-triggered workflow creates an address like `name@dtcdev.click`, with an allowlist of senders
- Workflows in git, with a CLI and skills so agents can write workflows too
- Replaying any run, or all failed runs in one go
- Real Python and JavaScript code steps, loops and branches
- Actions for my own systems, like creating invoice items in DataOps
- No per-run pricing. Dapier runs on Lambda, SQS and DynamoDB, with alarms on failures

In total, Dapier has 18 trigger connectors and 105 actions across about a dozen services and my own tools.

## Calendly

I used Calendly for booking calls with sponsors, collaborators and AI Shipping Labs members. Every "let's find a time" with a sponsor or collaborator went through my Calendly link.

I replaced it with [personal-scheduler](https://github.com/alexeygrigorev/personal-scheduler), a scheduler for one host: me. It has public booking links, an admin console behind the shared DataTalks.Club login and calendar access through Dapier. It runs on AWS serverless, like DataQnA.

<figure>
  <img src="../../assets/images/replacing-saas-tools/personal-scheduler-booking.png" alt="personal-scheduler booking page 'DataTalks.Club - General Chat', hosted by Alexey Grigorev, 30 min, online meeting, confirmed instantly on the host's calendar. A timezone selector set to Europe/Berlin, a December 2026 calendar with dots on days that have open times, a 'Next available day' button, and available times 11:00, 11:30, 14:00 and 16:00 for Tuesday, December 15. A 'Your details' panel on the right says no time is selected yet">
  <figcaption>The personal-scheduler booking page that replaced Calendly - pick a day, pick a time, and the meeting is confirmed on my calendar</figcaption>
</figure>

I kept the scheduler narrow, so people open a link and pick one of the free slots. After they enter their details, they get a calendar invitation. I manage meeting types, availability and bookings in the admin console.

It has a few things that Calendly didn't:

- It explains blocked slots. For each unavailable time, the admin view shows why: a conflict, not enough continuous time, a buffer or the notice period
- Calendar and Zoom tokens stay in Dapier, and the scheduler never stores them. It creates the Zoom meeting first, so the join link is already in the invite
- Each booking keeps a copy of its settings, so editing a meeting type later doesn't change existing appointments
- A long meeting has to fit into one free block, so a 3-hour slot can't cross lunch
- The links are the ones I need: a 30 and 60-minute DataTalks.Club call, an AI Shipping Labs call and a podcast link with 30 to 180-minute options

I didn't need multiple hosts, group events, payments or recurring bookings. So I didn't build them.

## DocuSign

I used DocuSign for contracts: freelancer agreements and sponsor contracts. I had the paid version.

Contracts are signed inside [DataOps](https://github.com/DataTalksClub/dataops). This has worked since early November 2026. DataOps creates a contract from a sponsor deal, emails the signers in order and keeps the signed document with the deal.

The subscription was inconvenient, because I had to pay for DocuSign every month, even in months when I didn't sign anything. I'd much rather pay per contract than for a subscription. With DataOps, I don't pay anything extra for signing. And I keep the contract next to the deal, without a second service to keep in sync.

DataOps uses a simple electronic signature under eIDAS, the EU regulation on electronic signatures. If a sponsor or the law ever needs a stronger signature, I'll go back to a provider for that case.

Signing in DataOps does a few things DocuSign didn't:

- The contract is part of the deal. It stores a copy of the deal terms, so editing the deal later can't change a contract I already sent
- Signing needs 30 days' notice. DataOps refuses to sign unless the sponsorship starts at least 30 days later
- Signing links work once, expire and are bound to the signer's email. The sponsor signs first, then me
- The final PDF has an audit page and a hash, and a `verify` command checks it for tampering
- Everything works from the CLI, like `dataops sponsors contract send`

## Trello

I used Trello for the DataTalks.Club board, with all my recurring work as cards.

Now I use the task tracker in [DataOps](https://github.com/DataTalksClub/dataops), the same one the /todo command and the invoice automations write to. I imported the active Trello cards in June 2026, and I don't use Trello anymore.

<figure>
  <img src="../../assets/images/replacing-saas-tools/dataops-cards.png" alt="DataOps Cards board in dark theme with three columns - Preparation (43), Announced (6) and After event (7). Cards for course cohort launches, podcasts, newsletters and workshops each show a type label, date, task progress like 5/9 tasks, the next step, and chips such as '3 waiting', '6 missing proof' and '3 overdue'. The left sidebar has sections for Tasks, Operations (Newsletter, Calendar, Podcast, CRM, Finance, Bookkeeping, Inventory), Marketing and Knowledge">
  <figcaption>The DataOps Cards board that replaced Trello - every course launch, podcast, newsletter and workshop is a card built from a template, with its tasks, the next step, and how many tasks are still missing proof</figcaption>
</figure>

Every course launch, podcast, newsletter and workshop is a card built from a template.

The tracker does a few things Trello couldn't:

- Tasks know what access they need. A template step lists the accounts it requires, like YouTube or Luma. An agent without that access leaves the task to someone who has it
- A task can require proof before it's closed, like a link or an uploaded file
- Recurring tasks follow rules. A date that falls on a weekend moves to Monday, and I get an alarm if a daily run is missed
- When an event or a podcast release date moves, the open tasks move with it
- Agents use the same API as the UI, plus the `dataops` CLI and an MCP server
- Emails, the /todo command and other sources land in an intake queue, so nobody copies them over by hand

The CRM data I moved from Airtable became pipelines here too:

- A sponsor deal is one record from the first contact to payment. When a payment arrives, DataOps creates a task to mark the invoice as paid
- Podcast episodes have release slots, and an episode's tasks move with its release date
- Creating an event card invites the guest automatically

## Dropbox

I used Dropbox for storing invoices and preparing reports for my bookkeeping. Zapier automated that part, with the invoice automations from the Zapier section. Podcast recordings also went to a shared Dropbox folder.

I didn't pay for Dropbox, so this one wasn't about the subscription.

Invoices and reports now live in DataOps. Invoice emails come in through Dapier, and DataOps imports each PDF as an expense draft. For AWS and Stripe invoices it extracts the fields from the PDF, and anything it can't read reliably stays a manual draft.

Nothing goes into the books on extraction alone. I have to verify the invoice, the actual payment date and the actual amount in euros. A receipt in dollars doesn't prove what the bank charged me. Until I check, the invoice stays pending.

The same review actions work in the Finance screen, through the API and in the `dataops invoices` CLI. So an agent can process invoices the same way I do. The reports come from the bookkeeping ledger in the Finance section.

This setup does more than Dropbox and Zapier did together:

- Extraction has cross-checks. Known invoice layouts use templates with arithmetic checks. Other layouts use an LLM plus an independent check, and any doubt sends the invoice to review
- Missing VAT is never guessed
- File names are fixed and never overwritten, and every written file is read back and checked
- DataOps also parses bank statements, builds export packages for my accountant and estimates German taxes

## Running costs

The subscriptions I replaced added up to roughly €9.5k per year, about €790 per month. Most of it was MailChimp.

Here's what the replacements cost in a normal month:

| Replacement | Per month |
| --- | --- |
| AWS account - Dapier, DataOps, DataQnA, personal-scheduler and the domain | about $38 before tax |
| Newsletter sends through SES - around $12 per send, 5-7 sends | $60-85 |
| Relay's half of the Contabo server | about €35 |

That's about €130-145 per month, or €1,600-1,750 per year. So I save around €7,700-7,900 per year.

I'd treat the AWS number as an upper bound. A normal day costs about $1.20, plus $3 per month for DNS. The same account also hosts a few of my side projects, so these tools cost a bit less.

Here's where the AWS money goes:

- DynamoDB is the biggest line. Almost all of it comes from DataOps reading its CRM and task tables. DataQnA's table costs about $0.10 per month, and the scheduler's about $0.01
- Encryption keys and CloudWatch alarms cost a few dollars each. They're fixed and don't grow with usage
- Lambda, which runs all the code, cost $0.02 for the whole of November. API Gateway cost $0.39
- The dtcdev.click domain costs $3 per year, and its DNS zone $0.50 per month

Relay doesn't run on AWS. It runs with Coolify on a Contabo server that costs €70.44. The same server also runs the DataTalks.Club and AI Shipping Labs websites, so I count half of it as Relay.

## The downside: it's my infrastructure now

With SaaS, someone else runs the infrastructure and deals with the surprises. Now the surprises are mine.

On 16 November, AWS cost me $8.66 in one day instead of the usual $1. Before the first full newsletter send through Relay, an agent ran a capacity test in production. It sent about 60,000 test emails to addresses on my dev domain, dtcdev.click.

Nobody thought about who else receives mail for that domain, and Dapier does. It refused every one of those emails because the sender wasn't on the allowlist. But before refusing, it saved each email to its inbox table and read the workflow configuration. That's about 60,000 large writes and millions of reads in an hour and a half.

The test also counted against my SES sending quota, and it left 50,000 junk rows in Dapier's inbox table.

$7 isn't a lot of money. But it shows the kind of problem I own now: two of my own tools interacting in a way I didn't plan. No alarm went off, and the account had no budget alert either.

Here's what I did about it:

- I added a rule to Relay's agent instructions: no load tests against production SES or real mailboxes. Agents should use a fake SES backend, or the SES mailbox simulator for a few real checks
- I deleted the junk rows instead of waiting a month for them to expire

Agents don't always follow instructions, so the next step is checks in code:

- Relay should refuse a campaign with more than a few recipients on my own domains, unless it's marked as a test that never reaches real SES
- Dapier should check the sender before storing anything
- Alarms on email volume, DynamoDB usage and AWS costs should alert me within an hour

## Keeping eight apps manageable

With eight replacements, I run eight small apps. Without shared parts, each would have its own look and its own login. Two shared pieces prevent that: a design system and an auth package.

## dakit

[dakit](https://github.com/DataTalksClub/dakit) is the design system for my internal tools: DataOps, Dapier, DataQnA, Relay and whatever comes next. It has tokens, base styles, a small set of components and guidelines.

I didn't design it from scratch. I merged the two best styles I already had. DataOps had neutral, GitHub-like surfaces with one blue accent, and Dapier had strict status colors and a good dark theme.

I use the DataOps look as the reference. When the spec and an app disagree, the app changes.

It's plain CSS and JSON with no dependencies.

An app includes one stylesheet:

```html
<link rel="stylesheet" href="path/to/dakit/dist/dakit.css">
```

I wrote the principles down so the agents building my apps follow them:

- Calm surfaces with one accent. Gray does the work, and color goes to the accent and to status
- Green, amber and red appear only to report a state
- Numbers, IDs and code use IBM Plex Mono, and regular text uses Inter
- No vanity metrics. Instead of KPI tiles, a screen shows the list of things that need attention
- The build checks color contrast in both themes and fails if a pair is too weak
- The dark theme remaps the same colors instead of redesigning the app
- Everything is self-hosted, with no dependencies

dakit also has the shared app shell with the sidebar, top bar and account menu. It includes dialogs, list-detail views, tag inputs and the device-login code display too.

## auth

[auth](https://github.com/DataTalksClub/auth) is the shared login for all these tools, at auth.dtcdev.click.

The policy is short:

- Google is the only way to sign in. There are no usernames or passwords
- Only verified `@datatalks.club` Google accounts get in
- The check runs on the first sign-up and on every sign-in after that

Each app handles its own sign-in flow and its own session. So a new app gets login by registering a client, without building auth.

The same package handles CLI login. Agents and I use these tools from the terminal, so that matters. The CLI shows a code, I approve it in the browser where I'm already signed in, and the app gives the CLI its own credential. That's how `dataops`, `dapier` and the other CLIs log in.

## The FAQ assistant

Alex Litvinov built and hosted the DataTalks.Club FAQ assistant on Fly, with a managed vector database. Every time it broke, I had to ask him to fix it, and he was paying for it. So I started a replacement that runs within free tiers on Lambda or Cloudflare. It uses plain text search instead of a vector database.

## Open questions

- Airtable - what will replace the Slack invite form?
- MailChimp - is the MailChimp subscription cancelled now that the newsletter goes through Relay?
- Dapier - the repo copies of the Telegram todo and YouTube workflows are marked as disabled drafts; the live ones are in Dapier's managed store. Confirm they are the ones running
- What else broke or took longer than expected? (The 16 November load test is one example)

## Sources

- Typefully posts with Airtable registration links, e.g. 2026-06-18 and 2026-06-29 (LLM Zoomcamp, ids 9549104, 9549329)
- [20260720_164822_AlexeyDTC_msg4784_transcript.txt](../../inbox/used/20260720_164822_AlexeyDTC_msg4784_transcript.txt)
- [datatalks-club-playbooks-and-agents.md](../datatalksclub/datatalks-club-playbooks-and-agents.md)
- [20260619_090339_AlexeyDTC_msg4619_transcript.txt](../../inbox/used/20260619_090339_AlexeyDTC_msg4619_transcript.txt)
- [20260619_085045_AlexeyDTC_msg4605_transcript.txt](../../inbox/used/20260619_085045_AlexeyDTC_msg4605_transcript.txt)
- Bookkeeping export, ~/prod/dataops/bookkeeping-20261016/transactions.json (covers Jan 2025 - Aug 2026)
- [20260619_085722_AlexeyDTC_msg4612.md](../../inbox/used/20260619_085722_AlexeyDTC_msg4612.md)
- Telegram chat with Valeriia, 2024-09-23 (~/prod/telegram-exports/valeriia/messages12.html)
- Telegram chat with Valeriia, 2026-08-06 (~/prod/telegram-exports/valeriia/messages36.html)
- Telegram chat with Valeriia (~/prod/telegram-exports/valeriia/messages28.html)
- [20260213_171420_AlexeyDTC_msg1637_transcript.txt](../../inbox/used/20260213_171420_AlexeyDTC_msg1637_transcript.txt)
- DataOps git history, 2026-10-11 to 2026-10-19 (Airtable import of companies, deals, podcast episodes; Airtable content fields on sponsor deliverables); Airtable base export at ~/prod/dataops-airtable
- course-management-platform git history: "Add course registration campaigns" (2026-06-08), "Add registration landing-page admin to cadmin" (2026-06-15)
- Source: https://github.com/DataTalksClub/relay/blob/main/docs/mailchimp-migration.md
- Source: https://github.com/DataTalksClub/relay/blob/main/README.md
- Source: https://github.com/DataTalksClub/dataqna/blob/main/README.md and https://github.com/DataTalksClub/dataqna/blob/main/docs/specification.md
- Telegram chat with Valeriia (~/prod/telegram-exports/valeriia/messages.html)
- Source: https://github.com/DataTalksClub/dapier/blob/main/README.md and https://github.com/DataTalksClub/dapier/blob/main/docs/connector-coverage-matrix.md
- Telegram chat with Valeriia, 2025-2026 (~/prod/telegram-exports/valeriia/messages14.html, messages17.html, messages18.html, messages34.html, messages36.html)
- Source: https://github.com/alexeygrigorev/personal-scheduler/blob/main/README.md
- Source: https://github.com/alexeygrigorev/personal-scheduler/blob/main/docs/personal-scheduling-specification.md
- Telegram chat with Valeriia (~/prod/telegram-exports/valeriia/messages15.html, messages31.html, messages37.html)
- DataOps git history: "feat(frontend): contract dialog on deal page and standalone e-signing page" (2026-11-02), "verify built-in eIDAS-SES contract e-signing is live" (2026-11-05)
- Source: https://github.com/DataTalksClub/dataops/blob/main/docs/sponsor-contract-esigning.md
- Alexey, chat message, 2026-11-27
- Alexey, chat message, 2026-11-27 (newsletter via Relay; Airtable and Zapier cancelled; moved off Trello)
- Trello export, ~/prod/trello/20261014-212224-01-trello-october.json
- Source: https://github.com/DataTalksClub/dataops/blob/main/README.md
- DataOps git history: "Import active Trello cards as workflow work" (2026-06-28), "Trello import links each Card to its Template or refuses" (2026-10-15)
- Alexey, chat message, 2026-11-27 (stopped using Dropbox, was not paying for it)
- Source: https://github.com/DataTalksClub/dataops/blob/main/backend/docs/templates/part-2-event-templates.md and https://github.com/DataTalksClub/dataops/blob/main/backend/docs/templates/part-3-periodic-operations-templates.md
- Alexey, chat message, 2026-11-27 (Dropbox was for invoices and reports, automated via Zapier, now in DataOps)
- Source: https://github.com/DataTalksClub/dataops/blob/main/docs/invoice-publication.md
- DataOps git history: "feat: review and publish forwarded invoice expenses" (2026-10-02), "Redesign the Finance overview as one calm annual report" (2026-11-12)
- Course management platform: Source: https://github.com/DataTalksClub/course-management-platform/blob/main/docs/datamailer-integration.md and https://github.com/DataTalksClub/course-management-platform/blob/main/docs/cross-sell.md; git history 2026-10-28 to 2026-11-16
- Source: https://github.com/DataTalksClub/relay/blob/main/docs/data-model.md and https://github.com/DataTalksClub/relay/blob/main/docs/business-metrics.md
- Source: https://github.com/DataTalksClub/relay/blob/main/docs/api.md
- Source: https://github.com/DataTalksClub/relay/blob/main/docs/inbound-routing.md
- Source: https://github.com/DataTalksClub/relay/blob/main/cli/README.md
- Source: https://github.com/DataTalksClub/dataqna/blob/main/docs/specification.md
- Source: https://github.com/DataTalksClub/dataqna/blob/main/docs/api.md
- Source: https://github.com/DataTalksClub/dapier/blob/main/plugins/telegram/README.md and https://github.com/DataTalksClub/dapier/blob/main/workflows/ods-berlin-breakfast.yaml
- Source: https://github.com/DataTalksClub/dapier/blob/main/plugins/hub/README.md
- Source: https://github.com/DataTalksClub/dapier/blob/main/docs/branching-and-conditions.md and https://github.com/DataTalksClub/dapier/blob/main/docs/connectors/ai.md
- Source: https://github.com/DataTalksClub/dapier/blob/main/docs/builtin-mailboxes-webhooks.md
- Source: https://github.com/DataTalksClub/dapier/blob/main/docs/connector-coverage-matrix.md
- Source: https://github.com/DataTalksClub/dataops/blob/main/docs/v1-workflow-data-model.md
- DataOps git history, 2026-10-10 to 2026-11-15
- Source: https://github.com/DataTalksClub/dataops/blob/main/docs/email-document-intake.md
- Source: https://github.com/DataTalksClub/dataops/blob/main/docs/invoice-extraction.md
- Source: https://github.com/alexeygrigorev/personal-scheduler/blob/main/src/scheduler/availability.py
- Source: https://github.com/DataTalksClub/dataops/blob/main/backend/src/sponsorContracts/types.ts; DataOps git history 2026-11-02 to 2026-11-05
- Source: https://github.com/DataTalksClub/dakit/blob/main/README.md
- Source: https://github.com/DataTalksClub/dakit/blob/main/docs/family.md
- Source: https://github.com/DataTalksClub/dakit/blob/main/docs/principles.md
- Source: https://github.com/DataTalksClub/dakit/blob/main/docs/adoption.md
- Source: https://github.com/DataTalksClub/auth/blob/main/README.md
- Alexey, chat message, 2026-11-27 (DataQnA is serverless, so hosting costs significantly less)
- AWS Cost Explorer for the dtcdev account, monthly cost by service, August - November 2026 (November covers 1-26 November)
- DynamoDB cost split by each table's consumed read and write capacity units in CloudWatch, 1-26 November 2026
- Route 53 domain list: dtcdev.click registered through Amazon Registrar, $3 charge in May 2026
- Alexey, chat message, 2026-11-27 (SES costs around $12 per send for the entire mailing list)
- DataOps bookkeeping, Contabo "Cloud VPS Hosting", 70.44 EUR, 2026-10-21
- Alexey, chat message, 2026-11-27 (Relay shares the Contabo server with the DTC and AISL sites, about half of it is Relay)
- Alexey, chat message, 2026-11-27 (Airtable was used for CMP registrations, the internal CRM, and managing website uploads)
- Source: https://github.com/DataTalksClub/datatalksclub.github.io/blob/main/scripts/dataops.py; commit "Generate website pages from DataOps instead of Airtable" (2026-10-17); the old Airtable import (scripts/airtable.py, generate_all.yaml) is removed in https://github.com/DataTalksClub/datatalksclub.github.io/pull/131
- Alexey, chat message, 2026-11-27 (the Airtable scripts in the website repo are not used anymore)
- Alexey, chat message, 2026-11-27 (the Slack invite form still uses Airtable on the free plan, to be removed soon)
- Investigation of the 2026-11-16 spike: CloudWatch metrics and Dapier worker logs for 08:25-09:50 UTC (59,602 'inbound email refused: sender not allowed' log lines for dev@dtcdev.click from relay@datatalks.club), Relay capacity-test report /home/alexey/tmp/agent-reports/2026-11-16-relay-131k-readiness.md, Dapier engine/worker.py and inbox.py
- Source: https://github.com/DataTalksClub/relay/pull/167
- Safeguard proposal from the 2026-11-16 investigation: Relay mailing/services/campaigns.py (queue_campaign), Dapier engine/worker.py and triggers/email_refusals.py, dapier/template.yaml alarms, aws-infra cost anomaly monitor
- Alexey, chat message, 2026-11-27 (sending emails with Dapier, using its CLI for ad-hoc automation because it holds all the tokens)
- Alexey, chat message, 2026-11-27 (pays for six AI subscriptions: Claude, Codex, Grok, Gemini, Z.ai, OpenCode Go)
