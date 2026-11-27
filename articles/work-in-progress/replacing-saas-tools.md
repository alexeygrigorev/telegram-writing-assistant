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

[The very first web page for DTC](https://web.archive.org/web/20201101141103/https://www.datatalks.club/) was created on MailChimp and stayed there utill [I created a website in December 2020](https://web.archive.org/web/20201203220727/https://www.datatalks.club/). 

<figure>
  <img src="../../assets/images/replacing-saas-tools/dtc-first-website.png" alt="The first DataTalks.Club page: 'Do you want to: Talk about data science, machine learning, and engineering? Discuss career options? Get personalized mentoring? Join our slack community!' with an email address field and a Join Now button">
  <figcaption>The first DataTalks.Club page, made with MailChimp - enter your email and get a Slack invite</figcaption>
</figure>

It was also the tool that allowed me to make money with DataTalks.Club. Every Monday at 10:00 we send a weekly newsletter, and it contains a sponsored block. Because of that, I could leave my full-time job and make DataTalks.Club my main focus. 

But at some point it became too expensive. It was by far my most expensive subscription. The current plan I have costs $810 per month for 250,000 contacts, so almost $10k per year. And it was a very serious discount I managed to get from the MailChimp sales team. The standard rate for a newsletter of my size starts at $1,325 per month for 130,000-150,000 contacts, so almost $16k per year.

<figure>
  <img src="../../assets/images/replacing-saas-tools/mailchimp-pricing-130k.png" alt="Mailchimp Compare Marketing plans page with Contacts set to 130,001-150,000 and USD selected. Premium starts at $1,325 per month; Standard, Essentials and Free show 'Contact limit exceeded'">
  <figcaption>MailChimp's list price for 130,000-150,000 contacts: Premium only, starting at $1,325 per month</figcaption>
</figure>

Yes, MailChimp was making it possible for me to earn money. But at the same time I was always tempted by AWS SES - the email service from Amazon. 

But SES only sends emails, there's nothing on top of it. If you want to send via SES, you need

- Get your account approved and get out of the SES sandbox
- Handle bounces and spam complaints, and keep a suppression list not to email these peole again
- Constantly ask AWS to increase your limits
- Unsubscribe links and the one-click unsubscribe headers Gmail and Yahoo now require
- Set up SPF, DKIM and DMARC for the domain (TODO explain)
- Tracking opens and clicks
- Signup forms, double opt-in and managing the lists themselves

But the price was very templing: in eu-west-1 you pay $0.10 per 1000 emails, so an email campaign with 130k subscribers costs only $12-13. That's roughly $60 per months, so more than 10x cheaper than the deal I got. 

But it took me a long time to migrate to SES fully.

In addition to DataTalks.Club I have other projects that require emails. My vision was to create a common service for them.

I started it in May 2026. I already used SES for AI Shipping Labs, so I ported this code into a separate service, and then included the course management platform and a few small internal tools. 

Starting from September I started to prepare the big migration: setting up proper production environment, making sure all the limits are in place, and testing it on smaller campaigns. Until in November 9 I could run the entire newsletter #302 with all 130k subscribers thourgh this srevice. Afther that 303 and 304 also went though it. 

I call this service [Relay](https://github.com/DataTalksClub/relay).

<figure>
  <img src="../../assets/images/replacing-saas-tools/relay-dashboard.png" alt="Relay dashboard for the DTC Newsletter client in dark theme. Status cards show complaints (none above 0.1%), recent delivery incidents and 0 waiting emails. Recent Campaign Activity lists a draft and three sent DataTalks.Club Weekly issues - 'Our new free course starts next week' (131,241 recipients, 130,939 delivered), 'Run AI pipelines with Snowflake and Airflow' (131,268 recipients, 130,936 delivered) and 'Product Shipping with AI: from idea to real users' (131,415 recipients, 131,037 delivered). A Deliverability Attention panel lists a complaint with the address blurred">
  <figcaption>The Relay dashboard for the newsletter - three weekly issues sent to about 131,000 subscribers each, with delivery issues and complaints in one place</figcaption>
</figure>

Relay now runs email and background jobs for all DataTalks.Club services. The clients use the HTTP API to submit a task, get the task ID and can check the status. 



<figure>
  <img src="../../assets/images/replacing-saas-tools/relay-newsletter-304.png" alt="DataTalks.Club Weekly #304 from November 23, 2026 in a Gmail inbox, with the subject 'Product Shipping with AI: from idea to real users', an Unsubscribe link next to the sender, the DTC logo, a short summary of the week and a sponsored block">
  <figcaption>DataTalks.Club Weekly #304, sent on 23 November 2026 through Relay instead of MailChimp</figcaption>
</figure>

MailChimp has a convenient drag&drop interface for desinigng emails, but Relay has API and CLI, so AI can prepare the newsletter, and I only check the results. 

## Slido

<figure>
  <img src="../../assets/images/replacing-saas-tools/slido-logo.png" alt="Slido logo: a green circle with a white s next to the word slido in green">
</figure>

I used Slido for Q&A during events, podcasts and course launch streams. 

Around September, I got an email from the Slido team saying that my plan expires and I need to renew it. 

<figure>
  <img src="../../assets/images/replacing-saas-tools/slido-renewal-email.png" alt="Email from Slido: 'Your Slido Engage plan linked to your account expires today. To continue using Slido, simply go to your account and renew your plan now.' with a Renew now button and a note that the account will not renew automatically">
  <figcaption>The email from Slido that promted me to clone it</figcaption>
</figure>

I thought, "It's just a page with a QR code and a list of questions". One hour later I had a replacement. It was the easiest service to replace.

I called it [DataQnA](https://github.com/DataTalksClub/dataqna). It works in the same way as Slido: attendees join a room by link or QR code, ask questions and upvote the questions from others. I answer the top-ranked ones from a presentation view that I share on stream.

So it's a 100% clone of Slido but with better integration with my other tools.

<figure>
  <img src="../../assets/images/replacing-saas-tools/dataqna-office-hours.png" alt="YouTube stream 'Production AI Agents for Generative Media: Office Hours Week 2' showing the DataQnA presentation view: a QR code and the join link qna.dtcdev.click/r/production-ai-agents-for-generative-media on the left, and a list of attendee questions ranked by upvotes on the right, each with answer buttons. A 'Marked answered - Undo' toast is visible, with '+5 more in the queue' and a footer with Undo, Spotlight, QR code, Dark and Fullscreen controls. Alexey's webcam is in the corner">
  <figcaption>DataQnA during office hours for the Production AI Agents for Generative Media course - the room link and QR code stay on screen, questions are sorted by upvotes, and "answered" can be undone</figcaption>
</figure>

As with Relay, I made sure it has an API, so I can fully automate the process of creating and archiving rooms there, and pulling out quesitons.

I didn't need live polls, quizzes, word clouds and gamification, so I didn't implement them. I only needed the Q&A part.

## Zapier

<figure>
  <img src="../../assets/images/replacing-saas-tools/zapier-logo.png" alt="Zapier logo: an orange underscore followed by the word zapier in black">
</figure>

I used Zapier a lot for automating many parts of DataTalks.Club operations. It has been with me since 2020 as well. At the beginnign I got very exited about all these automatins, but soon I disovered that I very quicly hit the plan limits. So I had to scale many of my automations down, but I still used it for many things, incuding:

- Reposting new YouTube videos to the announcements channel
- A /todo command in my Telegram group that posted a task into a Google spreadsheet
- Multiple invoice automations that saved invoices to Dropbox for my bookkeeping reports

I tried to replace Zapier multiple times, but with no luck: other services in this space cost roughtly the same, and self-hosting open-source tools like n8n would be $30 per months too.

But in July 2026 I decided to ask my agents to reimplement Zapier. I'm very creative with names, so I called the alternative ["Dapier"](https://github.com/DataTalksClub/dapier).

I knew that renting a server for hosting it would cost money, so I decided to run it completely serverless. It also integrates with Relay, so I can build email automations too. 

<figure>
  <img src="../../assets/images/replacing-saas-tools/dapier-workflows.png" alt="Dapier Workflows page listing published workflows with their apps, latest run and an On toggle - for example 'Zoom → Upload to S3, hub session', 'Email to agents → Hub session', 'Render finished invoice → DataOps, upload to Dropbox', 'Email to invoice → Merge PDFs, DataOps +2 more' and 'Drive file created → Upload to S3'. Tabs for Workflows, Schedules, Hooks and Polls, with Import YAML and Export all buttons">
  <figcaption>The Dapier workflow list - each workflow is named after its trigger and actions, and can be imported and exported as YAML</figcaption>
</figure>

I added a visual designer, but the actual workflows are stored in git as Yaml files.

<figure>
  <img src="../../assets/images/replacing-saas-tools/dapier-email-to-invoice.png" alt="Dapier workflow designer for 'Email to invoice → Merge PDFs, DataOps +2 more' in Canvas mode. The flow starts with 'Email arrives' (route equals invoice), then a Python code step, then an IF/ELSE condition on has_attachment, branching to a Date/time step and another Python code step. The side panel shows the email trigger and sample fields such as trigger.from, trigger.subject, trigger.s3 and trigger.dkim_signatures. Buttons for Duplicate, Test run, Publish draft and Revert, and a Canvas/YAML switch">
  <figcaption>The invoice workflow in the Dapier designer - an email trigger, Python code steps and a condition. The same workflow can be edited as YAML</figcaption>
</figure>

All my Zapier automations now run through Dapier.

<figure>
  <img src="../../assets/images/replacing-saas-tools/youtube-slack-before-after.png" alt="Two Slack messages side by side from the YouTube app. Left, with the Zapier icon: 'New video on our YouTube channel! Building an AI Platform: SDK Design, Model Routing, Vector Search & Evals' with a link and the video preview. Right, with a tomato icon for Dapier: 'New video on our YouTube channel! Navigating the Maze of Production Machine Learning' with a link and the video preview">
  <figcaption>The new-video post in Slack: sent by Zapier before (left) and by Dapier now (right)</figcaption>
</figure>

Since I'm not resticted by Zapier's limits, I can automate much more than previosly:

- Automating Telegram messages
- Monitoring all AI and Data newsletters to see if there's a new potential sponsor
- ...

And I can add my own integrations easilty, like:

- When a zoom call ends, trigger a coding agent on my hetzner
- Make a routing decision based on Jev
- Extract eveyrthing from invoices and put it into our accounting system
- Save leads to our internal CRM

In total, Dapier has 18 trigger connectors and 105 actions across about a dozen services and my own tools.

Dapier also has CLI, which lets me do a lot of ad-hoc automations directly from my terminal:

- Sending emails via Gmail
- Sending messaages in Slack
- Pulling data from Zoom for ad-hoc processing
- Publishing social media posts 
- Getting files from GDrive and Dropbox 

It gets a bit expensive with the all these automations I run (TODO Cost) so I will probably soon migrate it to a small server outside of AWS.


## Calendly

<figure>
  <img src="../../assets/images/replacing-saas-tools/calendly-logo.png" alt="Calendly logo: a blue C-shaped icon next to the word Calendly in blue">
</figure>

Calendly is a very convenient tool for booking calls with sponsors, collaborators and AI Shipping Labs members.

Like with Slido, I got a notification saying that my plan will renew soon. I cancelled it and replaced it with [personal-scheduler](https://github.com/alexeygrigorev/personal-scheduler). 

It has multiple public booking links, integration with Calendar and Zoom via Dapier, and runs on AWS Serverless.

<figure>
  <img src="../../assets/images/replacing-saas-tools/personal-scheduler-booking.png" alt="personal-scheduler booking page 'DataTalks.Club - General Chat', hosted by Alexey Grigorev, 30 min, online meeting, confirmed instantly on the host's calendar. A timezone selector set to Europe/Berlin, a December 2026 calendar with dots on days that have open times, a 'Next available day' button, and available times 11:00, 11:30, 14:00 and 16:00 for Tuesday, December 15. A 'Your details' panel on the right says no time is selected yet">
  <figcaption>The personal-scheduler booking page that replaced Calendly - pick a day, pick a time, and the meeting is confirmed on my calendar</figcaption>
</figure>

It wasn't as straighforward to clone it as Slido, but after a few iterations it was working. And now it's integrated into the AI Shipping Labs platform for the community members to book a call with me.

## DocuSign

<figure>
  <img src="../../assets/images/replacing-saas-tools/docusign-logo.png" alt="DocuSign logo: a red and purple overlapping square icon next to the word docusign in black">
</figure>

I used DocuSign for freelancer agreements and sponsor contracts. I don't have a log of them, but to use DocuSign I had to have a subscription. I always wanted to switch to a different service that would provide volume-based prices, but eventually I just included it into our own ops system, and it's been working since early november. 

It's even more convenient because eveyrthing is a part of one flow, so I can keep sponsors, deals and the contracts together in one place. 

I use a simple electronic signature - eIDAS, the EU regulation on electronic signatures. All I needed was to ask AI to implement it and that was it. 

## Trello

<figure>
  <img src="../../assets/images/replacing-saas-tools/trello-logo.png" alt="Trello logo: a blue board icon next to the word Trello in blue script">
</figure>

All the operational work in DataTalks.Club was managed in Trello. Every newsletter, podcast, webinar and book of the week was a card, created from a template card and moved through the columns. 

<figure>
  <img src="../../assets/images/replacing-saas-tools/trello-board.png" alt="DataTalks.Club Trello board with columns Templates (11), Preparation (8), Announced (1), After event (0) and Done (105). Template cards for the weekly newsletter, book of the week, podcast and webinar; cards like '[Podcast] 2026-SEP-07 - Topic - Brett Coleman', '[Webinar] 2026-SEP-15 - Topic - Irina Krotova' and '[Newsletter] Weekly email #311 (11 JAN 2027) - Snowplow' with checklist counts such as 8/42 and 0/15">
  <figcaption>The DataTalks.Club Trello board: template cards on the left, then each event moving from Preparation to Done</figcaption>
</figure>

Inside each card, we have a description with links to the process documents and a bunch of checklist.

<figure>
  <img src="../../assets/images/replacing-saas-tools/trello-card.png" alt="Trello card '[Webinar] 2026-SEPT-07-Topic- Daan Di Scala' in the Announced column, with links to process documents, the guest email blurred, Luma, Meetup and YouTube links marked TODO, a 'Reach out to guest' checklist at 60%, and an activity log of checklist items completed by the operations manager, each linking to a Google Doc">
  <figcaption>A webinar card in Trello: links to the process docs, placeholders for the event links and a checklist</figcaption>
</figure>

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

The tasks from all the cards end up in one work queue, sorted by urgency. I can filter it by who does the work and by what access a task needs:

<figure>
  <img src="../../assets/images/replacing-saas-tools/dataops-work-queue.png" alt="DataOps Work Queue filtered to one assignee, showing 25 of 64 actionable tasks, most urgent first. Filters for Assignee, Needs (any resource) and Browser (any execution need). Each row shows where the task comes from (a workshop, a newsletter issue, a podcast, a sponsor or a course cohort launch), the task itself, notes like 'Waiting for Alexey', and how late it is">
  <figcaption>The DataOps work queue: every open task from every card in one list, most urgent first</figcaption>
</figure>

The CRM data I moved from Airtable became pipelines here too:

- A sponsor deal is one record from the first contact to payment. When a payment arrives, DataOps creates a task to mark the invoice as paid
- Podcast episodes have release slots, and an episode's tasks move with its release date
- Creating an event card invites the guest automatically

## Dropbox

<figure>
  <img src="../../assets/images/replacing-saas-tools/dropbox-logo.png" alt="Dropbox logo: a blue open-box icon made of diamonds next to the word Dropbox in black">
</figure>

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
