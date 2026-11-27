---
title: "The SaaS Tools I Replaced with My Own"
created: 2026-11-27
updated: 2026-11-27
tags: [saas, automation, agents, datatalks-club, infrastructure, costs]
status: draft
---


For years DataTalks.Club ran on a stack of SaaS subscriptions: Airtable, MailChimp, Slido, Zapier, Calendly, DocuSign. With coding agents it became realistic to replace them with small tools tailored to our case. Since there are agents now, it is finally possible to take this on.

The result: the subscriptions cost roughly €9.5k per year, and the replacements cost about €1,600-1,750 per year to run. That saves around €7,700-7,900 per year - about €650 per month - and most of it comes from replacing MailChimp. The details are in "What it costs to run" below.

Part of the saving goes back into AI. I pay for six AI subscriptions - Claude, Codex, Grok, Gemini, Z.ai and OpenCode Go - and the agents running on them built these tools. The money that used to go to SaaS now at least partly offsets them.

Most of the replacements share the same shape: Python on AWS serverless (Lambda, API Gateway, DynamoDB, SQS), a shared DataTalks.Club login for the admin side, and an API so agents and scripts can drive them instead of clicking through a UI.

| Service | Price |
| --- | --- |
| MailChimp | €700 per month |
| Zapier | $40 per month |
| Airtable | $240 per year |
| Slido | €180 per year |
| Calendly | $144 per year |
| DocuSign | €96 per year |

In total, roughly €9.5k per year.

I also moved off Trello and Dropbox. Neither was a paid subscription, so they aren't in the table, but they're covered at the end of the list below.

## Airtable

What we used it for, three things:

1. Collecting registrations for the course management platform. Registration forms for all courses ran on Airtable, and course announcements linked to Airtable forms
2. Our internal CRM - sponsors, companies, deals and podcast guests
3. Managing the website content. People profiles, book of the week, events and podcast episodes were entered in Airtable, and a daily script pulled the records, generated the website pages, and marked them as "Done" in Airtable. The events base is the one we add events to

Why it stopped fitting: Airtable is a very easy way to create a form and then pull the data from it programmatically. That was its value for us. But everything went through Airtable, and integrating with it is a lot of pain - very hard to do. I wanted something more tailored to our case.

With agents, the "easy form" part stopped being an advantage. I can connect any custom database quickly, and when I need a new form, I ask AI to create it in my app. Twenty minutes later I have it - already connected to the right data, with no sync script in between. So there's no need for Airtable anymore.

It's also more integrated for the people registering. The form is part of the course platform, so someone who is already signed in doesn't have to type their email or details again - registering for the next course takes a few clicks.

What replaced it, one part at a time:

1. Registration moved into the [course management platform](https://github.com/DataTalksClub/course-management-platform). Registration campaigns landed on 2026-06-08 and a registration landing-page admin a week later
2. The CRM moved into [DataOps](https://github.com/DataTalksClub/dataops), our operations portal. In October 2026 it imported companies, deals and podcast episodes from Airtable, merging companies by domain and people by email
3. Website content moved into DataOps too. Since 2026-10-17 the website pages are generated from the DataOps API instead of Airtable. The old Airtable import is no longer used

The Airtable subscription is now cancelled. One form is still on Airtable - the Slack invite form. The free plan is enough for it, and it will be replaced soon too.

<figure>
  <img src="../../assets/images/replacing-saas-tools/cmp-registration-form.png" alt="Course registration form in the course management platform, dark theme, with the Email field pre-filled from the signed-in account ('Using your account email. Log out to use a different email address'), and fields for Name, Company name, Country, Role and Role and experience">
  <figcaption>Registration for Data Engineering Zoomcamp at courses.datatalks.club/register/de-zoomcamp/ - a form inside the course platform instead of an Airtable form. For signed-in users the email comes from their account</figcaption>
</figure>

### What Airtable didn't have

Registration is now part of the course itself, not a form that feeds a spreadsheet:

- Staff approve or reject applicants on an approval wall, and an approved applicant is enrolled in the course even if they created their account later
- Email has to be confirmed - an MX check, two reminders, and the registration expires after 7 days
- Newsletter consent is part of the form, and approved registrants become a Relay list with a personal invite link each
- After registering, people see up to three other courses and can sign up for several in one click without re-entering their details
- UTM and referrer attribution is tracked for every registration
- Staff get one daily digest instead of an email per registration

The website generator is stricter than the old import:

- One command per page: `python scripts/dataops.py podcast <episode>`, and the same for `person`, `book` and `event`
- Files are generated locally and nothing is committed automatically - I review the diff, build the site, then push
- An existing page is never overwritten, and `--dry-run` shows what would be written
- Speakers must already have a profile page, so a podcast page can't link to a person who doesn't exist

On the CRM side, the sponsor and podcast data that sat in Airtable is now a pipeline with rules, covered in the Trello section below.

## MailChimp

What we use it for: the weekly newsletter (around 130,000 subscribers, one send every Monday at 10:00 Berlin time, 5-7 sends per month) and course emails.

Why replace it: it is by far the most expensive subscription on the list - around 700 EUR per month in 2025-2026, about 13,600 EUR over 19 months.

What replaces it: [Relay](https://github.com/DataTalksClub/relay), which started as DataMailer. It began as an email service on top of Amazon Simple Email Service. Emails already worked in AI Shipping Labs, and I wanted to move that logic into a separate service so the course management platform and AI Shipping Labs share it. It has since grown into the service that runs email and background jobs for all DataTalks.Club services. A client calls the HTTP API, gets a task ID, and reads status from the same service - client projects don't deploy their own worker.

The plan was incremental from the start: first course management platform emails, then AI Shipping Labs emails, then possibly the weekly newsletter.

That last step has happened: the last two or three weekly newsletters already went out through Relay.

<figure>
  <img src="../../assets/images/replacing-saas-tools/relay-newsletter-304.png" alt="DataTalks.Club Weekly #304 from November 23, 2026 in a Gmail inbox, with the subject 'Product Shipping with AI: from idea to real users', an Unsubscribe link next to the sender, a 'View this email in your browser' link, the DTC logo, a short summary of the week, and a sponsored block below">
  <figcaption>DataTalks.Club Weekly #304, sent on 23 November 2026 through Relay instead of MailChimp</figcaption>
</figure>

The newsletter migration is the risky part, so it is designed to run both providers in parallel without sending anyone a duplicate:

- Every subscriber gets a stable bucket from 0 to 99, computed from a hash of their email
- One Mailchimp tag, `delivery-relay`, marks who goes through Relay for a given send. The Mailchimp campaign excludes that tag
- The share moves through 5%, 10%, 25%, 50%, 75% and 100% - roughly 6,500 subscribers in the first step
- Before each send, the Mailchimp and Relay recipient counts have to add up to the whole audience
- A stage only advances if hard bounces stay below 2% and complaints well below 0.1%
- Mailchimp sending is disabled only after at least one successful 100% Relay send

```python
def migration_bucket(email):
    ...
    return int(digest[:8], 16) % 100
```

### What MailChimp didn't have

- One contact, separate consent per product. The same person can be on the DataTalks.Club newsletter, a course list and AI Shipping Labs - one record, with subscriptions tracked per product. With MailChimp, separate audiences meant the same person stored and billed twice
- Nested lists for courses. A list like `ml-zoomcamp-2026:@e:@homework:homework-1` sits inside the course list, and adding someone to a child list adds them to every parent. Each member's data goes into the email template
- An API built for code. Every request carries an idempotency key - repeating it returns the original task, reusing it for different work returns an error. So a script that crashes halfway can safely run again
- Background jobs. Relay also runs signed webhook calls with retries, longer jobs that report back when done, and cron schedules that fire once after downtime instead of catching up. Each Django project no longer needs its own worker
- Delivery events pushed back into our apps. The course platform and AI Shipping Labs learn about deliveries, bounces and unsubscribes through an outbox, per message
- Inbound mail. Mail to our addresses lands in Relay's mailbox, with spam blocked before it is stored, and can trigger Dapier workflows
- A CLI for agents. An agent can pipe its output into an email with `relay`, attachments included
- Deliverability evidence we own: DMARC reports archived and parsed, a monthly DKIM check, and alerts when SES events are missing or late

What it deliberately does not have: a drag-and-drop editor, automations and customer journeys, A/B testing, landing pages. Emails are versioned templates in Markdown.

## Slido

What we used it for: Q&A during events, podcasts and course launch streams. For events without a Luma page, the Slido link went straight into the announcement, and course Q&A sessions used it too.

What replaced it: [DataQnA](https://github.com/DataTalksClub/dataqna), a self-hosted Slido replacement running serverless on AWS, live at qna.dtcdev.click. Attendees join a room by link or QR code without signing in, ask questions and upvote each other's. The host answers the top-ranked ones from a projector-ready presentation view.

<figure>
  <img src="../../assets/images/replacing-saas-tools/dataqna-office-hours.png" alt="YouTube stream 'Production AI Agents for Generative Media: Office Hours Week 2' showing the DataQnA presentation view: a QR code and the join link qna.dtcdev.click/r/production-ai-agents-for-generative-media on the left, and a list of attendee questions ranked by upvotes on the right, each with pin and answer buttons. A 'Marked answered - Undo' toast is visible, with '+5 more in the queue' and a footer with Undo, Spotlight, QR code, Dark and Fullscreen controls. Alexey's webcam is in the corner">
  <figcaption>DataQnA during office hours for the Production AI Agents for Generative Media course - the room link and QR code stay on screen, questions are sorted by upvotes, and "answered" can be undone</figcaption>
</figure>

Two decisions made it simpler than Slido:

- No join code. Slido needs one because a participant has to find the room. In DataQnA the link is the room
- Every room can be created and driven through a REST API, so recurring events are scripted rather than clicked

Live polls, quizzes, word clouds and gamification were left out on purpose.

### What Slido didn't have

- A permanent `/live` link. It always points to whichever room is open right now. I put it once into a podcast description or a course syllabus and never update it
- Rooms created by scripts. The API takes an idempotency key, so a script that creates one room per podcast episode can run again safely. Rooms can be created as drafts weeks ahead and close themselves at a set time - after a one-hour podcast or a four-month cohort. The response includes the public link and a QR code
- Co-host codes instead of accounts. A guest host gets a passcode for one room - no email, no account, and revoking it works on the next request
- A projector-first presentation view. One pinned question, undo on "answered", no spinners on the shared screen, and a big QR code while the room is still empty
- Data that is ours. Each room has its own retention period, archived rooms are deleted after 7 days unless reopened, there is no tracking or third-party scripts, and IP addresses are only stored hashed for rate limiting
- Questions are capped at 234 characters, so every question fits on one card. No downvotes
- Hosting costs significantly less. DataQnA is serverless - API Gateway, two Lambda functions and a DynamoDB table - so the cost follows actual usage instead of a yearly Slido plan

Things I removed on purpose a day after the first version: a moderation queue, join codes and exports. Moderation is now just deleting a question after the fact.

## Zapier

What we used it for, on the minimal plan:

- Reposting new YouTube videos to the announcements channel
- A /todo command in our chat with Grace
- An invoice automation that saved invoices to Dropbox for our financial reports

At one point I had cut Zapier down to just the YouTube one.

What replaced it: [Dapier](https://github.com/DataTalksClub/dapier), a small, code-configured automation runner on AWS serverless. Connectors turn external events into a common format, YAML workflows match those events, and actions deliver signed webhooks or call the DataOps and Slack APIs. YouTube comes in through WebSub, email events come from Relay.

<figure>
  <img src="../../assets/images/replacing-saas-tools/dapier-workflows.png" alt="Dapier Workflows page listing published workflows with their apps, latest run and an On toggle - for example 'Zoom → Upload to S3, hub session', 'Email to agents → Hub session', 'Render finished invoice → DataOps, upload to Dropbox', 'Email to invoice → Merge PDFs, DataOps +2 more' and 'Drive file created → Upload to S3'. Tabs for Workflows, Schedules, Hooks and Polls, with Import YAML and Export all buttons">
  <figcaption>The Dapier workflow list - each workflow is named after its trigger and actions, and can be imported and exported as YAML</figcaption>
</figure>

Workflows are files, not clicks: you save one with `dapier workflows save file.yaml` and promote it with `dapier workflows publish`.

<figure>
  <img src="../../assets/images/replacing-saas-tools/dapier-email-to-invoice.png" alt="Dapier workflow designer for 'Email to invoice → Merge PDFs, DataOps +2 more' in Canvas mode. The flow starts with 'Email arrives' (route equals invoice), then a Python code step, then an IF/ELSE condition on has_attachment, branching to a Date/time step and another Python code step. The side panel shows the email trigger and sample fields such as trigger.from, trigger.subject, trigger.s3 and trigger.dkim_signatures. Buttons for Duplicate, Test run, Publish draft and Revert, and a Canvas/YAML switch">
  <figcaption>The invoice workflow in the Dapier designer - an email trigger, Python code steps and a condition. The same workflow can be edited as YAML</figcaption>
</figure> Each action is mapped to its Zapier counterpart, like Slack find-or-create channel, Zoom create meeting or Google Calendar events.

All three Zapier automations now run through Dapier. The /todo command and the invoice automation changed on the way: with Zapier they wrote rows into a Google Spreadsheet, now they create tasks in our internal task tracker in DataOps.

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

Dapier also holds the connections to other services. personal-scheduler reads the calendar through it, and its CLI covers services like Typefully - the post exports used for this article went through `dapier typefully`.

### What Zapier didn't have

Telegram is the clearest example. Zapier has a basic Telegram bot integration, but our Telegram workflows need more than "new message" and "send message":

- Taps on inline buttons come in as their own event
- Messages can go into a specific forum topic, and the topic of incoming messages is kept
- The bot can pin and unpin messages. A scheduled workflow for our Berlin breakfast meetups sends the message, pins it, and unpins the previous one
- One workflow can be started from both email and Telegram - the todo intake takes tasks from an email address and from three Telegram triggers

Beyond Telegram, I now use Dapier for things I never used Zapier for:

- Sending emails. A workflow can send email directly, so notifications and reports don't need a separate service
- Ad-hoc automation from the terminal. Dapier holds all the tokens - Google, Slack, Zoom, Dropbox, Typefully - so its CLI is a single way to reach all those services. When I or an agent need a one-off script, like exporting all my Typefully posts for this article, there's no new OAuth app to set up and no token to paste anywhere. The CLI asks Dapier and Dapier makes the call

The rest of the list:

- A shared token broker. Dapier keeps the OAuth connections, and my own tools ask it for short-lived tokens - personal-scheduler gets calendar and Zoom access this way, DataOps gets Google Sheets and Dropbox. Refresh tokens never leave Dapier. In Zapier, connections are locked inside Zapier
- Handing work to a coding agent. A workflow step can start a headless agent session with acceptance criteria, and the result comes back as an event or an email
- LLM steps. A branch can be chosen by an LLM, and there is a step for structured extraction. Paid API costs are tracked
- Email addresses by publishing a workflow. An email-triggered workflow claims `name@dtcdev.click`, with an allowlist of senders and an inbox showing what came in and what happened to it
- Workflows in git. YAML files, a CLI for everything, a visual designer that saves to git, and skills so agents can write workflows themselves
- Replay any run, bulk-replay failures, and failures count as recovered once a later run succeeds
- Real Python and JavaScript code steps, loops, branches that join back together
- Actions for our own systems: creating invoice and sponsor intake items in DataOps, checking a course in the course management platform, rendering HTML to PDF
- YouTube through push notifications instead of polling
- No per-task pricing - it runs on Lambda, SQS and DynamoDB, with alarms on failures

In total: 18 trigger connectors and 105 actions across Telegram, Slack, Google (Sheets, Drive, Docs, Calendar, Gmail, YouTube), Zoom, Dropbox, S3, email, DataOps, the course platform, LLMs and Typefully.

The Zapier subscription is cancelled.

## n8n

Before Dapier we tried n8n. We set up a server for it but never really used it. There was no subscription, but the server cost around $30 per month, so I stopped it. That server was later replaced with one that runs our Telegram bot and other tools.

## Calendly

What we used it for: booking calls - 30-minute meetings, intros and demos with sponsors, AI Shipping Labs calls. Every "let's find a time" with a sponsor or collaborator went through calendly.com/dtc-alexey.

What replaced it: [personal-scheduler](https://github.com/alexeygrigorev/personal-scheduler), a Calendly replacement for a single host. Public booking links with duration-aware availability, an admin console behind the shared DataTalks.Club login, and calendar access through Dapier. Python on AWS serverless - Lambda, DynamoDB and an SQS worker.

<figure>
  <img src="../../assets/images/replacing-saas-tools/personal-scheduler-booking.png" alt="personal-scheduler booking page 'DataTalks.Club - General Chat', hosted by Alexey Grigorev, 30 min, online meeting, confirmed instantly on the host's calendar. A timezone selector set to Europe/Berlin, a December 2026 calendar with dots on days that have open times, a 'Next available day' button, and available times 11:00, 11:30, 14:00 and 16:00 for Tuesday, December 15. A 'Your details' panel on the right says no time is selected yet">
  <figcaption>The personal-scheduler booking page that replaced Calendly - pick a day, pick a time, and the meeting is confirmed on my calendar</figcaption>
</figure>

The spec keeps it deliberately narrow: invitees open a link, see bookable times, pick a slot, enter their details and get a calendar invitation. The host manages meeting types, availability and bookings. It explicitly says not to turn it into a multi-tenant scheduling platform. The spec came with 47 acceptance tests.

### What Calendly didn't have

- "Why is this time unavailable?" The admin preview shows the reason for every blocked slot - a conflict, not enough continuous time, buffers, notice period, limits or an integration failure
- Credentials stay in Dapier. The scheduler gets short-lived calendar and Zoom tokens from Dapier and never stores Google refresh tokens. The Zoom meeting is created before the calendar event, so the join link is already in the invite
- Each booking keeps a snapshot of its settings, so editing a meeting type later doesn't change existing appointments
- Strict rules: a long meeting has to be one unbroken block, so a 3-hour slot can't cross lunch, and an incomplete calendar response counts as busy, not free
- Links made for us: a DataTalks.Club 30 and 60-minute call, an unlisted AI Shipping Labs community call, and a podcast link with 30 to 180-minute options

What it deliberately does not have: multiple hosts, round-robin, group events, payments, SMS, recurring bookings, a workflow builder.

## DocuSign

What we used it for: contracts - freelancer agreements and sponsor contracts. I had the paid version.

What replaced it: contract e-signing built into [DataOps](https://github.com/DataTalksClub/dataops), live since early November 2026. DataOps generates a contract from an approved sponsor deal, emails the signers in order, and keeps the completed document and the evidence with the deal.

The design document is honest that this is not about money. DocuSign Personal is 9 EUR per month, and at our volume a hosted plan may be cheaper than building and maintaining a signing flow. The reason was integration: the contract status and the signed document stay connected to the deal, without a second signing service and duplicate workflow state.

It is a Simple Electronic Signature under eIDAS - not Advanced or Qualified. The decision is to be revisited if a counterparty or the law requires a stronger signature.

### What DocuSign didn't have

- The contract is part of the deal. It must name a deal and stores a snapshot of its terms, so editing the deal later can't change a contract that was already sent
- A 30-day rule. Signing is refused unless the sponsorship starts at least 30 days later, with a guard against backdating
- Signing links are single-use, expire, and are bound to the signer's email. Signers go in order - sponsor first, then me. The final PDF has an audit page and a SHA-256 hash, and a `verify` command checks it for tampering
- Everything is in the CLI: `dataops sponsors contract create|send|status|audit|verify`

## Trello

What we used it for: the DataTalks.Club board with our recurring work as cards.

What replaced it: the task tracker in [DataOps](https://github.com/DataTalksClub/dataops) - the same internal tracker the /todo command and invoice automation now write to. DataOps handles task workflows, cards, recurring work, required links and execution state. Active Trello cards were imported as workflow work on 2026-06-28, and later the import linked each card to its template or refused it. We have moved off Trello completely.

<figure>
  <img src="../../assets/images/replacing-saas-tools/dataops-cards.png" alt="DataOps Cards board in dark theme with three columns - Preparation (43), Announced (6) and After event (7). Cards for course cohort launches, podcasts, newsletters and workshops each show a type label, date, task progress like 5/9 tasks, the next step, and chips such as '3 waiting', '6 missing proof' and '3 overdue'. The left sidebar has sections for Tasks, Operations (Newsletter, Calendar, Podcast, CRM, Finance, Bookkeeping, Inventory), Marketing and Knowledge">
  <figcaption>The DataOps Cards board that replaced Trello - every course launch, podcast, newsletter and workshop is a card built from a template, with its tasks, the next step, and how many tasks are still missing proof</figcaption>
</figure>

### What Trello didn't have

- Tasks know what access they need. A template step lists the accounts it requires - YouTube, Luma, Mailchimp - and an agent without that access leaves the task to someone who has it
- Proof before closing. A task can require a link or an uploaded file as evidence, and it links to the process doc step it follows
- Recurring work with rules. Recurring tasks run on the server, carry their process doc, and a date that falls on a weekend moves to Monday. There are alarms if a daily run is missed
- Dates tied to events. When an event or a podcast release date moves, the open tasks move with it
- Built for agents. Agents use the same API as the UI, plus the `dataops` CLI and an MCP server, with scoped tokens
- Intake from other systems. Emails, the /todo command and other sources land in an intake queue instead of someone copying them over

The data that used to be in Airtable became pipelines here too:

- One sponsor deal record from the first contact to payment. A payment creates a "mark invoice paid" task for the deal owner, and bank rows are matched to invoices automatically
- A podcast pipeline. Release slots are provisional or final, release dates can't be out of order or two in one week, and the episode's tasks move with the release date
- Creating an event card invites the guest automatically

## Dropbox

What we used it for: storing invoices and preparing financial reports. That part was automated with Zapier - it was the invoice automation from the Zapier section. Podcast recordings also went to a shared Dropbox folder.

I wasn't paying for Dropbox, so this one is not about the subscription.

What replaced it: DataOps. Invoices and reports now live there. Invoice emails come in through Dapier, and DataOps imports each original PDF and stages an expense draft. For AWS and Stripe invoices it extracts the fields from the PDF; anything it can't read reliably stays a manual draft.

Nothing goes into the books on extraction alone. A person has to verify the invoice identity, the actual payment date and the actual EUR amount, with a note on the payment evidence. A USD receipt that shows a EUR tax conversion doesn't count as proof of what the bank charged. Until that check happens, the invoice stays pending.

The same review actions are available in the Finance screen, through the API and in the `dataops invoices` CLI - so an agent can process invoices the same way a person does. Reports come from the bookkeeping ledger in the Finance section, which was redesigned in November 2026 as a single annual report.

### What the Dropbox and Zapier setup didn't have

- Extraction with cross-checks. Known invoice layouts use templates with arithmetic checks. Other layouts use an LLM reader plus an independent regex check, and any doubt sends the invoice to review. Missing VAT is never guessed. Accuracy is tested on a set of real invoices, with a 98% bar for amounts
- Safe writes. File names are fixed and never overwritten, every written file and row is read back and checked, and existing formulas and formatting in the sheet are left alone
- Wider bookkeeping: bank statement parsers, accountant export packages that are blocked until payment evidence is there, and a German tax estimate

## What it costs to run

The subscriptions I replaced added up to roughly €9.5k per year - about €790 per month - most of it MailChimp. The breakdown is in the table at the top.

What they cost now, in a normal month without one-offs:

| Replacement | Per month |
| --- | --- |
| AWS account - Dapier, DataOps, DataQnA, personal-scheduler and the domain | about $38 before tax |
| Newsletter sends through SES - around $12 per send, 5-7 sends | $60-85 |
| Relay's half of the Contabo server | about 35 EUR |

That is about €130-145 per month, or €1,600-1,750 per year, against roughly €9.5k per year before. The saving is around €7,700-7,900 per year, about €650 per month. Most of it is MailChimp.

The AWS number is an upper bound. A normal day costs about $1.20, plus $3 of monthly charges for DNS. The same account also hosts a few of my side projects, so the share of these tools is a bit lower.

Where the AWS money goes on a normal day:

- DynamoDB is the biggest line. Almost all of it is DataOps reading its sponsor CRM, tasks and artifacts tables. DataQnA's table costs about $0.10 per month, personal-scheduler's about $0.01
- KMS encryption keys and CloudWatch alarms are a few dollars each. They are fixed costs - they don't grow with usage
- Lambda, which runs all the code, cost $0.02 for all of November. API Gateway cost $0.39. Serverless means DataQnA and personal-scheduler cost almost nothing between events
- The domain: dtcdev.click is registered through Route 53 for $3 per year, and its DNS zone is $0.50 per month

Relay doesn't run on AWS. It runs with Coolify on a Contabo VPS that costs 70.44 EUR. The same server also runs the DataTalks.Club and AI Shipping Labs websites, so I count half of it as Relay.

### The downside: it's my infrastructure now

With SaaS, someone else runs the infrastructure and absorbs the surprises. Now the surprises are mine.

On 16 November AWS cost $8.66 in one day instead of the usual $1. Before sending the weekly newsletter to the full list of about 131,000 subscribers through Relay for the first time, an agent ran a capacity test in production: about 60,000 synthetic emails to test addresses on our dev domain, dtcdev.click.

Nobody thought about who else listens to that domain. Dapier receives mail for dtcdev.click. It refused every one of those emails because the sender wasn't on the allowlist - but only after saving each email, up to 65 KB, to its trigger inbox, and reading the workflow configuration to decide what to do with it. That's about 60,000 large writes and millions of reads in an hour and a half. The test also counted against our SES sending quota and reputation, and it left 60,000 junk rows in Dapier's inbox table.

$7 is not a lot of money. But it shows the kind of problem I now own: two of my own tools interacting in a way nobody planned, with no alarm going off. No budget alert existed in the account either.

What I did about it:

- A rule in Relay's agent instructions: no load tests against production SES or real mailboxes. Use a fake SES backend, or the SES mailbox simulator for a handful of real checks
- Cleaning up the junk rows instead of waiting for them to expire

Instructions only work if the agent reads them. Guards in code would make it stick:

- Relay refuses a campaign with more than a few recipients on our own domains, unless it's marked as synthetic - and synthetic campaigns never reach real SES
- Dapier checks the sender before storing anything, and stores only the envelope for refused mail
- Alarms on email volume and DynamoDB usage, plus an AWS cost anomaly alert, so a day like this pages me within an hour

## How I keep them manageable: dakit and shared auth

With eight replacements I run eight small apps. Without shared foundations, each would have its own look and its own login. Two shared pieces prevent that: a design system and an auth package.

### dakit - one design system

[dakit](https://github.com/DataTalksClub/dakit) is the shared design system for the internal tools - DataOps, Dapier, DataQnA, Relay and whatever comes next. One visual language instead of four: tokens, base styles, a small set of components, and guidelines.

It was not designed from scratch. I merged the two strongest styles that already existed: DataOps (neutral GitHub-like surfaces, one blue accent, Inter and IBM Plex Mono) and Dapier (strict status-only color, monospace for data, a proper dark theme, contrast checked numerically). DataOps' look is the reference - when the spec and an app disagree, the app changes.

It is plain CSS and JSON with zero runtime dependencies. An app includes one stylesheet:

```html
<link rel="stylesheet" href="path/to/dakit/dist/dakit.css">
```

The principles are written down so that agents building the apps follow them, not just me:

- Calm surfaces, one accent. Gray does the work, color goes to one accent and to status
- Color is status, not decoration. Green, amber and red appear only to report state
- Data reads as data. Numbers, IDs and code are in IBM Plex Mono, prose in Inter
- No vanity metrics. No KPI tiles restating what the list below already says - show the list of things that need attention instead
- Contrast is a build error. The build checks WCAG contrast pairs in both themes and fails if one is off
- Dark is a remap, not a redesign
- Self-hosted and dependency-free

Beyond tokens, dakit has the shared app shell (sidebar, top bar, account menu, notifications), dialogs, list-detail split views, tag inputs and the device-login code display. Existing apps adopted it in one of two ways: DataOps and Relay pointed their old CSS variables at the dakit tokens, while Dapier and DataQnA changed their look in a few documented places - accent, surface tint, radius.

### auth - one login

[auth](https://github.com/DataTalksClub/auth) is the shared login for all these tools - a Cognito login at auth.dtcdev.click. The policy is short:

- Google is the only identity provider. There are no usernames and passwords
- Only verified `@datatalks.club` Google accounts get in
- The check runs on the first sign-up and on every later sign-in

Each app does its own authorization-code flow with PKCE, validates the token, and creates its own server-side session. So a new app gets login by registering a client, not by building auth.

The same package handles CLI login, which matters because agents and I use these tools from the terminal: `dtc_device_login` for Python and a Node version. The CLI shows a code, I approve it in the browser where I'm already signed in, and the app issues its own credential. That is how `dataops`, `dapier` and the other CLIs log in.

Deployment is through GitHub Actions with AWS OIDC - no long-lived AWS keys or Google OAuth secrets are stored in GitHub, and a live check after each deploy verifies both the allow and deny paths of the policy.

## The FAQ assistant

The DataTalks.Club FAQ assistant was built and hosted by Alex Litvinov on Fly, with a managed vector database. Every time it broke I had to ask him to fix it, and he was paying for it. So I started a replacement that runs on Lambda or Cloudflare within free tiers, with plain text search instead of a vector database.

## Open questions

- Airtable - what will replace the Slack invite form?
- MailChimp - is the Mailchimp subscription cancelled now that the newsletter goes through Relay?
- Calendly - personal-scheduler is deployed at scheduler.dtcdev.click (last deploy 2026-10-27). Has it replaced the public Calendly links yet?
- Dapier - the repo copies of the Telegram todo and YouTube workflows are marked as disabled drafts; the live ones are in Dapier's managed store. Confirm they are the ones running
- What else broke or took longer than expected? (The 16 November load test is one example, in the cost section)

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
