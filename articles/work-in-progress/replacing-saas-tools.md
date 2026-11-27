---
title: "The SaaS Tools I Replaced with My Own"
created: 2026-11-27
updated: 2026-11-27
tags: [saas, automation, agents, datatalks-club, infrastructure, costs]
status: draft
---

For years, I ran DataTalks.Club on a stack of SaaS products. In 2026 I replaced most of them with my own tools that cost a lot less and are better integrated with each other.

Together, those subscriptions used to cost me roughly €9.8k per year. Now the infra for running them costs around €1.6k per year. Which means, I save around €8.2k per year, and I can finally have a justification for paying $$$ for all the AI subscriptions.

Here's the list of tools I replaced:

| Service | Price |
| --- | --- |
| MailChimp | $810 per month |
| Zapier | $40 per month |
| Airtable | $240 per year |
| Slido | €180 per year |
| Calendly | $171 per year |
| DocuSign | €96 per year |

In total, roughly €9.8k per year.

I also moved off Trello and Dropbox. I wasn't paying for them, but the free versions weren't enough, and instead of upgrading, I implemented my own solutions. 

Most of my services are pretty lean and run on AWS Serverless (Lambda, API Gateway, DynamoDB, SQS), so I only pay for them when I actually use it. I put them all behind a custom SSO service, and make sure they have APIs and CLIs so that my agents can easily interact with them. 

In this article, I go through each of the tools, how I used it and how I went about replacing them.


## Airtable

<figure>
  <img src="../../assets/images/replacing-saas-tools/airtable-logo.png" alt="Airtable logo: a yellow, red and blue cube icon next to the word Airtable">
</figure>

Airtable is a very convenient service when you want to create a form, share it with others, and programmatically pull data out of it.

I used it extensively since I started DataTalks.Club in 2020:

- All signups for our courses were collected via Airtable 
- I used it as an internal CRM for sponsors, companies, deals as well as for managing podcast guests 
- Also I used it for managing the website content: my (human) assistant, who wasn't very tech-savy, would use it for entering people progiles, books, events, podcast episodes and all other content for [our website](https://datatalks.club/)
- Slack registraitons for people who had troubles joining our community

<figure>
  <img src="../../assets/images/replacing-saas-tools/airtable-people-table.png" alt="Airtable table of people profiles with columns for email, biography, picture, picture_url, github and linkedin. Emails, GitHub and LinkedIn handles are blurred">
  <figcaption>The Airtable table with people profiles. Scripts would automatically pull the data from Airtable for creating the website. </figcaption>
</figure>

Integraing Airtable was way easier than writing a custom backend for dealing with databases. But now I just ask AI to create a form and that's it - 20 minutes later I have an app. That's what I eventually did for all the cases where I used Airtable.

So now if you want to register for our course, you fill in a form on our course management platform and not on Airtable.

<figure>
  <img src="../../assets/images/replacing-saas-tools/cmp-registration-form.png" alt="Course registration form in the course management platform, dark theme, with the Email field pre-filled from the signed-in account ('Using your account email. Log out to use a different email address'), and fields for Name, Company name, Country, Role, and Role and experience">
  <figcaption>Registration for Data Engineering Zoomcamp at courses.datatalks.club/register/de-zoomcamp/ - a form inside the course platform instead of an Airtable form</figcaption>
</figure>

I moved things off Airtable one part at a time:

1. Registration moved into the [course management platform](https://github.com/DataTalksClub/course-management-platform) in June 2026
2. The CRM moved into [DataOps](https://github.com/DataTalksClub/dataops), my platorm for operations, in October 2026
3. The form for managing content is no longer needed because agents can push content directly to the website, so I removed it in October 2026

I still haven't fully migrated the Slack invite form, but I'm rebuilding the DataTalks.Club website right now and I won't need it there.


## MailChimp

<figure>
  <img src="../../assets/images/replacing-saas-tools/mailchimp-logo.png" alt="MailChimp logo: the Freddie chimp mascot and the word mailchimp on a yellow background">
</figure>

MailChimp allowed me to grow DataTalks.Club from 0 to more than 130,000 subscribers in the newsletter. 

When you register in DataTalks.Club, you enter your email and get the invite to Slack in your inbox. Since September 2020 till the middle of November 2026 this part was automated with MailChimp. 

Even the very first web page for DTC was created on MailChimp. You can still see it in the [Wayback Machine](https://web.archive.org/web/20201101141103/https://www.datatalks.club/), though the email form isn't visible there:

<figure>
  <img src="../../assets/images/replacing-saas-tools/dtc-first-website.png" alt="The first DataTalks.Club page: 'Do you want to: Talk about data science, machine learning, and engineering? Discuss career options? Get personalized mentoring? Join our slack community!' with an email address field and a Join Now button">
  <figcaption>The first DataTalks.Club page, made with MailChimp - enter your email and get a Slack invite</figcaption>
</figure>

It also allowed me to make money with DataTalks.Club. Every Monday at 10:00 we send a weekly newsletter, and it contains a sponsored block. Because of that, I could leave my full-time job and make DataTalks.Club my main focus. 

But at some point it became too expensive. It was by far my most expensive subscription. The current plan I have costs $810 per month for 250,000 contacts, so almost $10k per year. And it was a very serious discount I managed to get from the MailChimp sales team. The standard rate for a newsletter of my size starts at $1,325 per month for 130,000-150,000 contacts, so almost $16k per year:

<figure>
  <img src="../../assets/images/replacing-saas-tools/mailchimp-pricing-130k.png" alt="Mailchimp Compare Marketing plans page with Contacts set to 130,001-150,000 and USD selected. Premium starts at $1,325 per month; Standard, Essentials and Free show 'Contact limit exceeded'">
  <figcaption>MailChimp's list price for 130,000-150,000 contacts: Premium only, starting at $1,325 per month</figcaption>
</figure>

So the $810 I was paying was about 39% below the list price.

Yes, MailChimp was making it possible for me to earn money. But at the same time I was always tempted by AWS SES - the email service from Amazon. But SES only sends emails, and I didn't want to deal with everything around it myself:

- Getting out of the SES sandbox and asking AWS for higher sending limits
- Handling bounces and spam complaints, and keeping a suppression list so I don't email those people again
- Unsubscribe links and the one-click unsubscribe headers Gmail and Yahoo now require
- Setting up SPF, DKIM and DMARC for the domain
- Tracking opens and clicks
- Signup forms, double opt-in and managing the lists themselves


But eventually I switched to SES. The price in eu-west-1 is $0.10 per 1,000 emails, so a send to 130k subscribers costs around $12-13. 

It took me a long time to migrate to SES fully. It started in May 2026 as DataMailer, a small email service on top of SES. Emails already worked in AI Shipping Labs, and I wanted the course management platform to use the same logic. So I moved it into a separate service.

From there, it went step by step:

- May 2026: DataMailer could already import my MailChimp audience from an export
- July: it synced contacts and tags back to MailChimp, so MailChimp stayed up to date while I tested
- August: I renamed it to Relay, added background jobs and wrote down the plan for moving the newsletter
- September and October: I set up the production environment and moved it to my Contabo server
- 9 November: the first weekly newsletter, #302, went out through Relay, and #303 and #304 followed

The service I use now is [Relay](https://github.com/DataTalksClub/relay).

<figure>
  <img src="../../assets/images/replacing-saas-tools/relay-dashboard.png" alt="Relay dashboard for the DTC Newsletter client in dark theme. Status cards show complaints (none above 0.1%), recent delivery incidents and 0 waiting emails. Recent Campaign Activity lists a draft and three sent DataTalks.Club Weekly issues - 'Our new free course starts next week' (131,241 recipients, 130,939 delivered), 'Run AI pipelines with Snowflake and Airflow' (131,268 recipients, 130,936 delivered) and 'Product Shipping with AI: from idea to real users' (131,415 recipients, 131,037 delivered). A Deliverability Attention panel lists a complaint with the address blurred">
  <figcaption>The Relay dashboard for the newsletter - three weekly issues sent to about 131,000 subscribers each, with delivery issues and complaints in one place</figcaption>
</figure>

Relay now runs email and background jobs for all DataTalks.Club services. A client app calls the HTTP API, gets a task ID and checks the status later. The client apps don't need their own worker.

I moved the emails over one step at a time:

- First, the course management platform emails
- Then the AI Shipping Labs emails
- And finally the weekly newsletter

The last three weekly newsletters, #302, #303 and #304, went out through Relay, each to about 131,000 subscribers.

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
- A /todo command in my Telegram group that posted a task into a Google spreadsheet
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

## Services I couldn't replace

Some services I couldn't replace, or it didn't make sense to.

Loom is the first one. It's a video recorder: I record a video, and people can watch it through a link.

I calculated how much I'd pay for storing the videos and for letting people play them. The main cost was storage plus a content delivery network (CDN). When I record something, I want to make sure people can actually watch it.

A good CDN turned out to be expensive, and the Loom subscription was cheaper. So I don't need to replace it, because my own version would just cost me more.

Zoom is the second one. Zoom is just reliable, it just works. I don't even want to imagine writing something like Zoom. Everyone has Zoom, and asking people to use something else wouldn't work.

I use it for many things, like lessons and streams. The alternatives cost about the same, so it doesn't make sense for me to build my own.

And I'm still paying for Google Workspace, of course. I can't vibe-code that.

My bookkeeping shows that I also still pay for these services:

- Meetup Pro, $360 every six months
- Luma Plus for events
- Typefully for social media posts
- A custom domain on Substack, $50 per month
- ElevenLabs, about €196 per year
- Domains at GoDaddy

Then there's the infrastructure: AWS, Hetzner, Contabo and Cloudflare. I'm moving more and more of the AWS services to self-hosting too.

## Running costs

The subscriptions I replaced added up to roughly €9.8k per year, about €820 per month. Most of it was MailChimp.

Here's what the replacements cost in a normal month:

| Replacement | Per month |
| --- | --- |
| AWS account - Dapier, DataOps, DataQnA, personal-scheduler and the domain | about $38 before tax |
| Newsletter sends through SES - around $12 per send, 5-7 sends | $60-85 |
| Relay's half of the Contabo server | about €35 |

That's about €130-145 per month, or €1,600-1,750 per year. So I save around €8,050-8,200 per year.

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


## Zoom and Loom
