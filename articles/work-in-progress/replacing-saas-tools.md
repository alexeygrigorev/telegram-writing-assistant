---
title: "The SaaS Tools I Replaced with My Own"
created: 2026-11-27
updated: 2026-11-27
tags: [saas, automation, agents, datatalks-club, infrastructure, costs]
status: draft
---

For years, I ran DataTalks.Club on a stack of SaaS products. In 2026 I replaced most of them with my own tools that cost a lot less and are better integrated with each other.

Together, these services used to cost me roughly €9.8k per year and now it's down to €1.6k per year. So I save around €8.2k per year that I can use as a justification for paying $$$ for all the AI subscriptions.

Here's the list of tools I replaced:

| Service | Price |
| --- | --- |
| MailChimp | $810 per month |
| Zapier | $40 per month |
| Airtable | $240 per year |
| Slido | €180 per year |
| Calendly | $171 per year |
| DocuSign | €96 per year |

In total, the cost is roughly €9.8k per year.

I also moved off Trello. I wasn't paying for it, but the free version wasn't enough, and instead of upgrading, I implemented my own solution.

Most of my services are pretty lean and run on AWS Serverless (Lambda, API Gateway, DynamoDB, SQS), so I only pay for them when I actually use them. I put them behind a custom SSO service and make sure they have APIs and CLIs so that my agents can easily interact with them.

In this article, I go through each of the tools, how I used them and how I went about replacing them.


## Airtable

<figure>
  <img src="../../assets/images/replacing-saas-tools/airtable-logo.png" alt="Airtable logo: a yellow, red and blue cube icon next to the word Airtable">
</figure>

Airtable is a very convenient service when you want to create a form, share it with others, and programmatically pull data out of it.

I used it extensively for DataTalks.Club:

- Collecting signups for our courses
- An internal CRM for sponsors, companies, deals, and for managing podcast guests
- Managing [the website](https://datatalks.club/) content like people profiles, books, events, and podcast episodes
- Slack registrations for people who had trouble joining our community

<figure>
  <img src="../../assets/images/replacing-saas-tools/airtable-people-table.png" alt="Airtable table of people profiles with columns for email, biography, picture, picture_url, github and linkedin. Emails, GitHub and LinkedIn handles are blurred">
  <figcaption>The Airtable table with people profiles. Scripts would automatically pull the data from Airtable for creating the website. </figcaption>
</figure>

Integrating Airtable was way easier than creating a custom backend. But now I just ask AI to create a form and that's it - 20 minutes later I have an app. That's what I eventually did for all the cases where I used Airtable.

So now if you want to register for our course, you fill in a form on our course management platform and not on Airtable.

<figure>
  <img src="../../assets/images/replacing-saas-tools/cmp-registration-form.png" alt="Course registration form in the course management platform, dark theme, with the Email field pre-filled from the signed-in account ('Using your account email. Log out to use a different email address'), and fields for Name, Company name, Country, Role, and Role and experience">
  <figcaption>Registration for Data Engineering Zoomcamp at courses.datatalks.club/register/de-zoomcamp/ - a form inside the course platform instead of an Airtable form</figcaption>
</figure>

I moved things off Airtable one part at a time:

1. Registration moved into the [course management platform](https://github.com/DataTalksClub/course-management-platform) in June 2026
2. The CRM moved into [DataOps](https://github.com/DataTalksClub/dataops), my platform for operations, in October 2026
3. The form for managing content is no longer needed because agents can push content directly to the website, so I removed it in October 2026

I still haven't fully migrated the Slack invite form, but I'm rebuilding the DataTalks.Club website right now and I won't need it there.


## MailChimp

<figure>
  <img src="../../assets/images/replacing-saas-tools/mailchimp-logo.png" alt="MailChimp logo: the Freddie chimp mascot and the word mailchimp on a yellow background">
</figure>

MailChimp allowed me to grow DataTalks.Club from 0 to more than 130,000 subscribers in the newsletter. 

When you register in DataTalks.Club, you enter your email and get the invite to Slack in your inbox. From September 2020 until the middle of November 2026 this part was automated with MailChimp. 

[Even the very first web page for DTC](https://web.archive.org/web/20201101141103/https://www.datatalks.club/) was created on MailChimp! It stayed there until I created [the current version in December 2020](https://web.archive.org/web/20201203220727/https://www.datatalks.club/). 

<figure>
  <img src="../../assets/images/replacing-saas-tools/dtc-first-website.png" alt="The first DataTalks.Club page: 'Do you want to: Talk about data science, machine learning, and engineering? Discuss career options? Get personalized mentoring? Join our slack community!' with an email address field and a Join Now button">
  <figcaption>The first DataTalks.Club page, made with MailChimp - enter your email and get a Slack invite</figcaption>
</figure>

It was also the tool that allowed me to make money with DataTalks.Club. Every Monday we send a weekly newsletter, and it contains a sponsored block. Because of that, I could leave my full-time job and make DataTalks.Club my main focus. 

But at some point it became too expensive. It was by far my most expensive subscription. The current plan I have is $810/month, or almost $10k/year. I was also lucky to get a serious discount - the standard rate for a list of this size is $1,325/month.

<figure>
  <img src="../../assets/images/replacing-saas-tools/mailchimp-pricing-130k.png" alt="Mailchimp Compare Marketing plans page with Contacts set to 130,001-150,000 and USD selected. Premium starts at $1,325 per month; Standard, Essentials and Free show 'Contact limit exceeded'">
  <figcaption>MailChimp's list price for 130,000-150,000 contacts: Premium only, starting at $1,325 per month</figcaption>
</figure>

Yes, MailChimp was making it possible for me to earn money. But at the same time I was always tempted by AWS SES - the email service from Amazon. It's cheap, but with SES, you can only send emails. There's nothing on top of it.

If you want to send via SES, you need to:

- Get your account approved and get out of the SES sandbox
- Handle bounces and spam complaints, and keep a suppression list so you don't email these people again
- Constantly ask AWS to increase your limits
- Add unsubscribe links and one-click unsubscribe headers
- Set up SPF, DKIM and DMARC for the domain - DNS records that prove that the emails really come from you, otherwise they end up in spam
- Track opens and clicks
- Build signup forms, double opt-in and manage the lists themselves

But the price difference was very very tempting: in eu-west-1 you pay $0.10 per 1,000 emails. This means an email campaign with 130k subscribers costs only $13, or $65/month.

I started using SES a few years ago, but because of this extra overhead, I never did much. Until 2026, when I started working on other projects that also required emails. 

In April 2026 we launched AI Shipping Labs and I already used SES for its emails. Then in May I decided to create a common service for handling emails across all my projects, so I pulled the SES code from AI Shipping Labs into a separate service. 
Then it was included in the course management platform and a few internal tools. 

In September I started preparing the big migration from MailChimp:

- setting up a proper production environment that can handle 130k emails
- making sure all the limits are in place
- testing it on smaller campaigns

On November 9 I could finally send the entire newsletter #302 to all 130k subscribers through this service. After that, #303 and #304 went through it as well.

I call this service [Relay](https://github.com/DataTalksClub/relay).

<figure>
  <img src="../../assets/images/replacing-saas-tools/relay-dashboard.png" alt="Relay dashboard for the DTC Newsletter client in dark theme. Status cards show complaints (none above 0.1%), recent delivery incidents and 0 waiting emails. Recent Campaign Activity lists a draft and three sent DataTalks.Club Weekly issues - 'Our new free course starts next week' (131,241 recipients, 130,939 delivered), 'Run AI pipelines with Snowflake and Airflow' (131,268 recipients, 130,936 delivered) and 'Product Shipping with AI: from idea to real users' (131,415 recipients, 131,037 delivered). A Deliverability Attention panel lists a complaint with the address blurred">
  <figcaption>The Relay dashboard for the newsletter - three weekly issues sent to about 131,000 subscribers each, with delivery issues and complaints in one place</figcaption>
</figure>

Relay now runs email for all DataTalks.Club services. The clients use the HTTP API to submit a task, get the task ID and check the status of the task. 

<figure>
  <img src="../../assets/images/replacing-saas-tools/relay-newsletter-304.png" alt="DataTalks.Club Weekly #304 from November 23, 2026 in a Gmail inbox, with the subject 'Product Shipping with AI: from idea to real users', an Unsubscribe link next to the sender, the DTC logo, a short summary of the week and a sponsored block">
  <figcaption>DataTalks.Club Weekly #304, sent on 23 November 2026 through Relay instead of MailChimp</figcaption>
</figure>

MailChimp has a convenient Drag&Drop interface for designing emails, but Relay has an API and a CLI. This means my agents can prepare the newsletter, and I only need to check the results.

## Slido

<figure>
  <img src="../../assets/images/replacing-saas-tools/slido-logo.png" alt="Slido logo: a green circle with a white s next to the word slido in green">
</figure>

I used Slido for Q&A during events, podcasts and course launch streams. 

Around September, I got an email from Slido saying that my plan was expiring. 

<figure>
  <img src="../../assets/images/replacing-saas-tools/slido-renewal-email.png" alt="Email from Slido: 'Your Slido Engage plan linked to your account expires today. To continue using Slido, simply go to your account and renew your plan now.' with a Renew now button and a note that the account will not renew automatically">
  <figcaption>The email from Slido that prompted me to clone it</figcaption>
</figure>

I thought, "It's just a page with a QR code and a list of questions". I opened Claude and one hour later I had a replacement. It was the easiest service to replace.

I called it [DataQnA](https://github.com/DataTalksClub/dataqna). It works in the same way as Slido: attendees join a room, ask and upvote questions. I answer the top-ranked ones.

<figure>
  <img src="../../assets/images/replacing-saas-tools/dataqna-office-hours.png" alt="YouTube stream 'Production AI Agents for Generative Media: Office Hours Week 2' showing the DataQnA presentation view: a QR code and the join link qna.dtcdev.click/r/production-ai-agents-for-generative-media on the left, and a list of attendee questions ranked by upvotes on the right, each with answer buttons. A 'Marked answered - Undo' toast is visible, with '+5 more in the queue' and a footer with Undo, Spotlight, QR code, Dark and Fullscreen controls. Alexey's webcam is in the corner">
  <figcaption>DataQnA during office hours for the Production AI Agents for Generative Media course - the room link and QR code stay on screen, questions are sorted by upvotes, and "answered" can be undone</figcaption>
</figure>

Yes, it's a 100% clone of Slido, but with better integrations. As with Relay, I made sure it has an API, so I can fully automate the process of creating and archiving rooms there. 

## Zapier

<figure>
  <img src="../../assets/images/replacing-saas-tools/zapier-logo.png" alt="Zapier logo: an orange underscore followed by the word zapier in black">
</figure>

I used Zapier a lot for automating many parts of DataTalks.Club operations. I started using it in 2020 and I got very excited about all these automations. But soon I discovered that I hit the plan limits very quickly, so I had to scale it down.

I still used it for many things, including:

- Reposting new YouTube videos to the announcements channel
- A /todo command in my Telegram group that created a row in a Google spreadsheet
- Multiple invoice automations that saved invoices to Dropbox for my bookkeeping reports

I tried to replace Zapier multiple times, but with no luck: other services in this space cost roughly the same, and self-hosting open-source tools like n8n would be $30 per month too.

But in July 2026 I decided to ask my agents to reimplement Zapier. I'm very creative with names, so I called the alternative ["Dapier"](https://github.com/DataTalksClub/dapier).

I knew that renting a server for hosting it would cost money, so I decided to run it completely serverless.

<figure>
  <img src="../../assets/images/replacing-saas-tools/dapier-email-to-invoice.png" alt="Dapier workflow designer for 'Email to invoice → Merge PDFs, DataOps +2 more' in Canvas mode. The flow starts with 'Email arrives' (route equals invoice), then a Python code step, then an IF/ELSE condition on has_attachment, branching to a Date/time step and another Python code step. The side panel shows the email trigger and sample fields such as trigger.from, trigger.subject, trigger.s3 and trigger.dkim_signatures. Buttons for Duplicate, Test run, Publish draft and Revert, and a Canvas/YAML switch">
  <figcaption>The invoice workflow in the Dapier designer - an email trigger, Python code steps and a condition. The same workflow can be edited as YAML</figcaption>
</figure>

All my Zapier automations now run through Dapier. I also integrated it with Relay, so I could build email automations too.

<figure>
  <img src="../../assets/images/replacing-saas-tools/youtube-slack-before-after.png" alt="Two Slack messages side by side from the YouTube app. Left, with the Zapier icon: 'New video on our YouTube channel! Building an AI Platform: SDK Design, Model Routing, Vector Search & Evals' with a link and the video preview. Right, with a tomato icon for Dapier: 'New video on our YouTube channel! Navigating the Maze of Production Machine Learning' with a link and the video preview">
  <figcaption>The new-video post in Slack: sent by Zapier before (left) and by Dapier now (right)</figcaption>
</figure>

Since I'm not restricted by Zapier's limits, I can automate much more than previously:

- Automating Telegram messages
- Monitoring all AI and Data newsletters to see if there's a new potential sponsor
- Backing up new files from Google Drive to S3
- Forwarding emails to my coding agents, so they can work on them

And I can add my own integrations easily, like:

- When a Zoom call ends, trigger a coding agent on my Hetzner server
- Make a routing decision based on Jev
- Extract everything from invoices and put it into our accounting system
- Save leads to our internal CRM

In total, Dapier has 18 trigger connectors and 105 actions across about a dozen services and my own tools.

Dapier also has a CLI, which lets me do a lot of ad-hoc automations directly from my terminal:

- Sending and reading emails via Gmail
- Sending and reading messages in Slack
- Pulling data from Zoom
- Publishing social media posts 
- Getting files from GDrive and Dropbox 


## Calendly

<figure>
  <img src="../../assets/images/replacing-saas-tools/calendly-logo.png" alt="Calendly logo: a blue C-shaped icon next to the word Calendly in blue">
</figure>

Calendly is a very convenient tool for booking calls with sponsors, collaborators and AI Shipping Labs members.

A few months ago I needed to configure something in Calendly and saw that it would renew in May 2027. Inspired by the Slido rewrite, I cancelled my Calendly subscription and replaced it with [personal-scheduler](https://github.com/alexeygrigorev/personal-scheduler). 

It has multiple public booking links, integration with Google Calendar and Zoom via Dapier, and runs on AWS Serverless.

<figure>
  <img src="../../assets/images/replacing-saas-tools/personal-scheduler-booking.png" alt="personal-scheduler booking page 'DataTalks.Club - General Chat', hosted by Alexey Grigorev, 30 min, online meeting, confirmed instantly on the host's calendar. A timezone selector set to Europe/Berlin, a December 2026 calendar with dots on days that have open times, a 'Next available day' button, and available times 11:00, 11:30, 14:00 and 16:00 for Tuesday, December 15. A 'Your details' panel on the right says no time is selected yet">
  <figcaption>The personal-scheduler booking page that replaced Calendly - pick a day, pick a time, and the meeting is confirmed on my calendar</figcaption>
</figure>

It wasn't as straightforward to clone as Slido, but after a few iterations it was working. And now it's integrated into the AI Shipping Labs platform, so the community members can book a call with me.

## DocuSign

<figure>
  <img src="../../assets/images/replacing-saas-tools/docusign-logo.png" alt="DocuSign logo: a red and purple overlapping square icon next to the word docusign in black">
</figure>

I used DocuSign for freelancer agreements and sponsor contracts. I don't need to do it regularly, but I was still paying for the DocuSign subscription. I'd very much prefer volume-based pricing instead of a subscription, so I was already shopping for an alternative, when I realized that it's not that difficult to build an alternative. 

In the EU there's a regulation on electronic signatures called eIDAS.

In the simplest form, the signer gets a one-time link to their email and clicks "Sign". It's legally recognized and that's enough for freelancer agreements and sponsor contracts. All you need to do is keep track of who signed, when, and that the document didn't change afterwards. So I asked AI to implement it and it's been integrated into my ops platform since early November.

## Trello

<figure>
  <img src="../../assets/images/replacing-saas-tools/trello-logo.png" alt="Trello logo: a blue board icon next to the word Trello in blue script">
</figure>

All the operational work in DataTalks.Club was managed in Trello. For every newsletter, podcast, webinar and book of the week event, we created a card from a template and moved it through the stages of the process. 

<figure>
  <img src="../../assets/images/replacing-saas-tools/trello-board.png" alt="DataTalks.Club Trello board with columns Templates (11), Preparation (8), Announced (1), After event (0) and Done (105). Template cards for the weekly newsletter, book of the week, podcast and webinar; cards like '[Podcast] 2026-SEP-07 - Topic - Brett Coleman', '[Webinar] 2026-SEP-15 - Topic - Irina Krotova' and '[Newsletter] Weekly email #311 (11 JAN 2027) - Snowplow' with checklist counts such as 8/42 and 0/15">
  <figcaption>The DataTalks.Club Trello board: template cards on the left, then each event moving from Preparation to Done</figcaption>
</figure>

Inside each card, we have a description with links to the process documents and a bunch of checklists.

Trello is great, but I didn't like that I had to go through each of the cards to tick the tasks. I wanted to have one work queue that was coming from all the cards, plus some ad-hoc tasks on top of that. 

I attempted to do it multiple times. My first more-or-less successful attempt was called "DataTasks for DataTalks" and I described it in [I Built an AI Agent Team for Software Development and Tested on 5 Real Projects](https://aishippingblog.com/p/i-built-an-ai-agent-team-for-software). Eventually I merged it with my system for managing the process documents, and added bookkeeping, CRM and other things on top. Now all the DataTalks.Club operations are run in this system. I call it [DataOps](https://github.com/DataTalksClub/dataops). 

Like all the other tools, DataOps has an API and a CLI, so it integrates easily with the rest of the tools via Dapier, and my agents can use it for running day-to-day ops. 

<figure>
  <img src="../../assets/images/replacing-saas-tools/dataops-work-queue.png" alt="DataOps Work Queue filtered to one assignee, showing 25 of 64 actionable tasks, most urgent first. Filters for Assignee, Needs (any resource) and Browser (any execution need). Each row shows where the task comes from (a workshop, a newsletter issue, a podcast, a sponsor or a course cohort launch), the task itself, notes like 'Waiting for Alexey', and how late it is">
  <figcaption>The DataOps work queue: every open task from every card in one list, most urgent first</figcaption>
</figure>

The CRM data from Airtable moved here too. 

## Services I can't replace

There are services that I can't easily replace. 

One of them is Loom. It's a video recorder: I record a video, and immediately get a link that I can share with others. I use it for recording videos for my courses.

I'm not happy with it, so I wanted to create my own. But when I calculated how much I'd pay for storing the videos and for CDN, I decided to keep using Loom. A good CDN turned out to be more expensive than the money I pay for the subscription. Perhaps later I can automate YouTube integration, but it's not straightforward and can get me banned.

Zoom is another one. Zoom is reliable and everyone has it, and I use it a lot too. Building it would take ages. There are alternatives that I can potentially use, but they cost around the same. 

I'm also paying for Google Workspace for 3 DataTalks.Club accounts. I can't vibe-code that.

Finally, I pay $720/year for Meetup. Yes, it's not cheap, but they make it possible for people to discover events without me promoting them. 

And I pay for all that AI work, so all the money I save goes to Anthropic, OpenAI, Grok, Gemini, Z.ai, and OpenCode.

<figure>
  <img src="../../assets/images/replacing-saas-tools/still-not-rich-slide.png" alt="Hand-drawn slide: a sad stick figure labeled 'Me (still not rich)' next to a line chart where money goes down from €10,000 in January to below zero in August">
  <figcaption>A slide from my talk <a href="https://docs.google.com/presentation/d/1wrH2we0J4atE3Dt2afbhygyoyATCLybGIBdfj84IMYM/edit?usp=sharing">"Scaling AI Agent Teams Without Quality Compromises"</a></figcaption>
</figure>

## Costs

All the subscriptions I replaced roughly add up to €9.8k per year. Most of it was MailChimp, but others contributed too. 

The replacements are free*, with an asterisk. I have to host them somewhere. 

This is how much I pay for that:

| Replacement | Per month |
| --- | --- |
| Domain
| AWS SES | $60-85 |
| AWS (without SES) | about $38 |
| Relay's VPS | €35 |

That's about €130-145 per month, or €1,600-1,750 per year.

Here's the breakdown of the AWS costs:

- DynamoDB is the biggest expense: about $15/month
- Encryption keys and CloudWatch alarms cost a few dollars each
- Lambda cost $0.02 for the whole of November
- API Gateway cost $0.39
- The domain costs $3 per year, and its DNS zone $0.50 per month

Relay doesn't run on AWS. I rent two private servers that cost €70.44/month. These servers also run the DataTalks.Club and AI Shipping Labs websites, so I count only half of it as Relay's cost.

## The downside: it's my infrastructure now

I save a lot of money, but I have to deal with all this infrastructure and with the surprises that come with it. 

These services are essential for running DataTalks.Club as a business, so I have to make sure they are running. That means constant monitoring and fixing things when they break. Agents make it easier though, and a small delay if something is down is not the end of the world.

There are also surprises. On 16 November, AWS cost $8.66 instead of the usual $1. I was testing Relay to make sure we can send emails fast. We sent 60,000 emails, but the inbox was monitored by Dapier and triggered 60,000 automations. So that was a lot of writes and reads to DynamoDB. 

An extra $7.66 is not a big deal, and it could have been worse. But because I'm managing my infra for these services, I should be more careful and monitor usage to avoid future surprises.

As I was writing this article, I asked Claude if we can optimize how we use DynamoDB. It's now being fixed - but I will need to keep an eye on it and do it periodically. If I don't do this, $2 here and $3 there will amount to $500/month that will be difficult to untangle. 

<figure>
  <img src="../../assets/images/replacing-saas-tools/dataops-cost-fixes.png" alt="Terminal output from the agent's investigation: a table of DataOps fixes with savings per month and effort - guest-intake jobs about $1.8 (small), sponsor CRM half-price reads about $1.7 (one line), sponsor CRM index by record type about $2.5-3 total (medium), tasks page cursor and lightweight search about $1.5-2 (medium) - followed by a note that together this would bring DataOps from about $10 to roughly $2-3 a month">
  <figcaption>The agent's summary of the DataOps fixes and how much each one saves</figcaption>
</figure>


## Keeping apps manageable

I have to manage a lot of different apps now. Just in this article I mentioned six of them, but there are more. 

To keep it manageable I have a few shared resources.

The first one is [dakit](https://github.com/DataTalksClub/dakit) - the design system for all my internal tools. It has design tokens, base styles, a small set of components and guidelines.

Initially all my apps were different, so I'd spend time polishing the designs for each. Eventually I combined that into one design system, and all new projects use it for their UI. 

Another one is the shared single sign-on service that I use for all the apps. I can log in only using a Google account from a verified `@datatalks.club` address. It has two parts: the web part for signing in and the device flow part for making sure I can authenticate all the CLI tools. 

## Final thoughts

I started this to save money, and I did: around €8k per year. But the bigger win turned out to be time, because all these tools are now part of one flow.

This is what happens for a podcast episode:

- The guest gets a card in DataOps
- The calendar invite goes out through Dapier
- Questions from the audience come in through DataQnA
- The newsletter announcing the episode goes out through Relay

Before, I had to copy things between six different products by hand.

My agents use these tools more than I do. They work through the CLIs and APIs, and I mostly check the results. With SaaS products, I was always limited by what the vendor decided to expose.

I think it's a difficult time for SaaS businesses. Many products are just a form, a list or a simple workflow. Anyone with a coding agent can now rebuild the part they need in an afternoon. A SaaS product now needs a real moat.

The services that are hard to replace are protected by expensive infrastructure, network effects or reputation:

- Infrastructure that's expensive to run, like video in Loom and Zoom
- A network effect, like people discovering events on Meetup
- Reputation that takes years to build, like MailChimp's deliverability

If you're paying for a SaaS subscription that sends you a renewal email soon, check if it's one of the easy ones. Subscribe to see what I replace next.
