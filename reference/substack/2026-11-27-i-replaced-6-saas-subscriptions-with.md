---
title: "I Replaced 6 SaaS Subscriptions with Vibe-Coded Tools and Save €8k a Year"
date: 2026-11-27
url: https://aishippingblog.com/p/i-replaced-6-saas-subscriptions-with
---

For years, I ran DataTalks.Club on a stack of SaaS products. In 2026 I replaced most of them with my own tools that cost a lot less and are better integrated with each other.

Together, these services used to cost me roughly €9.8k per year and now it’s down to €1.6k per year. I now save around €8.2k per year.

Here’s the list of tools I replaced:

* MailChimp - $810/month
* Zapier - $40/month
* Airtable - $240/year
* Slido - €180/year
* Calendly - $171/year
* DocuSign - €96/year

In total, the cost is roughly €9.8k per year.

I also moved off Trello. I wasn’t paying for it, but the free version wasn’t enough, and instead of upgrading, I implemented my own solution.

Most of my services are pretty lean and run on AWS Serverless (Lambda, API Gateway, DynamoDB, SQS), so I only pay when I actually use them. I put them behind a custom SSO service and make sure they have APIs and CLIs so that my agents can easily interact with them.

In this article, I go through each of the tools, how I used them and how I went about replacing them.

## **Airtable**

![Airtable logo: a yellow, red and blue cube icon next to the word Airtable](https://substackcdn.com/image/fetch/$s_!O2xp!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Febb1683e-fe94-4980-a2e5-cc40e62a2bc4_3840x836.png)

Airtable is a very convenient service when you want to create a form, share it with others, and programmatically pull data out of it.

I used it extensively for DataTalks.Club:

* Collecting signups for our courses
* An internal CRM for sponsors, companies, deals
* Managing [the website](https://datatalks.club/) content like people profiles, books, events, and podcast episodes
* Slack registrations for people who had trouble joining our community

[![Airtable table of people profiles with columns for email, biography, picture, picture_url, github and linkedin. Emails, GitHub and LinkedIn handles are blurred](https://substackcdn.com/image/fetch/$s_!XFLp!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Fab3ff542-ed81-449f-8da9-6545222bba71_1090x528.png)](https://substackcdn.com/image/fetch/$s_!XFLp!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Fab3ff542-ed81-449f-8da9-6545222bba71_1090x528.png)

The Airtable table with people profiles. Scripts would automatically pull the data from Airtable for creating the website.

Before 2026, integrating Airtable was way easier than creating a custom backend. But now I just ask AI to create a form and 20 minutes later I have an app. That’s what I eventually did for all the cases where I used Airtable.

So now if you want to register for our course, you fill in a form on our course management platform and not on Airtable.

[![Course registration form in the course management platform, dark theme, with the Email field pre-filled from the signed-in account ('Using your account email. Log out to use a different email address'), and fields for Name, Company name, Country, Role, and Role and experience](https://substackcdn.com/image/fetch/$s_!bHZh!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F3659a8b8-2521-4c42-adfc-bad5cd0f4b1a_1162x770.png)](https://substackcdn.com/image/fetch/$s_!bHZh!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F3659a8b8-2521-4c42-adfc-bad5cd0f4b1a_1162x770.png)

[Registration for Data Engineering Zoomcamp](https://courses.datatalks.club/register/de-zoomcamp/) - a form inside the course platform instead of an Airtable form

I moved things off Airtable one part at a time:

1. Registration moved into the [course management platform](https://github.com/DataTalksClub/course-management-platform) in June 2026
2. The CRM moved into [DataOps](https://github.com/DataTalksClub/dataops), my platform for operations, in October 2026
3. The form for managing content is no longer needed because agents can push content directly to the website, so I removed it in October 2026

I still haven’t fully migrated the Slack invite form, but I’m rebuilding the DataTalks.Club website right now and I won’t need it there.

## **MailChimp**

![MailChimp logo: the Freddie chimp mascot and the word mailchimp on a yellow background](https://substackcdn.com/image/fetch/$s_!6G1j!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F9c9559cf-6bed-4e51-bfc6-b5528fe495f7_430x150.png)

MailChimp allowed me to grow DataTalks.Club from 0 to 130,000 subscribers in our weekly newsletter.

When you register in DataTalks.Club, you enter your email and get the invite to Slack in your inbox. From September 2020 until the middle of November 2026 this part was automated with MailChimp.

[Even the very first DTC webiste](https://web.archive.org/web/20201101141103/https://www.datatalks.club/) was created with MailChimp! It stayed there until I created [the current version in December 2020](https://web.archive.org/web/20201203220727/https://www.datatalks.club/).

[![The first DataTalks.Club page: 'Do you want to: Talk about data science, machine learning, and engineering? Discuss career options? Get personalized mentoring? Join our slack community!' with an email address field and a Join Now button](https://substackcdn.com/image/fetch/$s_!SzIe!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F906c0b18-d3bc-4cea-bdc4-166f22ef2452_1227x701.png)](https://substackcdn.com/image/fetch/$s_!SzIe!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F906c0b18-d3bc-4cea-bdc4-166f22ef2452_1227x701.png)

The first DataTalks.Club page, made with MailChimp - enter your email and get a Slack invite

It was also the tool that allowed me to make money with DataTalks.Club. Every Monday we send a weekly newsletter, and it contains a sponsored block. Because of that, I could leave my full-time job and make DataTalks.Club my main focus.

But at some point it became too expensive. It was by far my most expensive subscription. The current plan was $810/month, or almost $10k/year. I was also lucky to get a serious discount - the standard rate for a list of this size is $1,325/month.

[![Mailchimp Compare Marketing plans page with Contacts set to 130,001-150,000 and USD selected. Premium starts at $1,325 per month; Standard, Essentials and Free show 'Contact limit exceeded'](https://substackcdn.com/image/fetch/$s_!g-7I!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Ffc03a61d-36ee-4f3c-9648-1a9e271e9994_1356x716.png)](https://substackcdn.com/image/fetch/$s_!g-7I!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Ffc03a61d-36ee-4f3c-9648-1a9e271e9994_1356x716.png)

MailChimp’s list price for 130,000-150,000 contacts: Premium only, starting at $1,325 per month

Yes, MailChimp was making it possible for me to earn money. But at the same time I was spending a lot on it. So I was always tempted by AWS SES - the email service from Amazon. It’s very cheap, but it can only send emails - there’s nothing on top of it.

If you want to send via SES, you need to:

* Get your account approved and get out of the SES sandbox
* Handle bounces and spam complaints, and keep a suppression list so you don’t email these people again
* Constantly ask AWS to increase your limits
* Add unsubscribe links and one-click unsubscribe headers
* Set up SPF, DKIM and DMARC for the domain - DNS records that prove that the emails really come from you, otherwise they end up in spam
* Track opens and clicks
* Build signup forms, double opt-in and manage the lists themselves

But the price difference was very very tempting: in eu-west-1 you pay $0.10 per 1,000 emails. This means an email campaign with 130k subscribers costs only $13, or $65/month.

I started using SES a few years ago, but because of this extra overhead, I never did much. Until 2026, when I started working on other projects that also required emails.

In April 2026 we launched AI Shipping Labs and I already used SES for its emails. Then in May I decided to create a common service for handling emails across all my projects. I pulled the SES code from AI Shipping Labs into a separate service, and then in summer included it in the course management platform.

In September I started preparing the Big Migration from MailChimp:

* Setting up a proper production environment that can handle 130k emails and doesn’t take an entire day to run
* Making sure all the limits are in place
* Testing it on smaller campaigns

On November 9 I could finally send the entire newsletter #302 to all 130k subscribers through this service. After that, #303 and #304 went through it as well.

I call this service [Relay](https://github.com/DataTalksClub/relay).

[![Relay dashboard for the DTC Newsletter client in dark theme. Status cards show complaints (none above 0.1%), recent delivery incidents and 0 waiting emails. Recent Campaign Activity lists a draft and three sent DataTalks.Club Weekly issues - 'Our new free course starts next week' (131,241 recipients, 130,939 delivered), 'Run AI pipelines with Snowflake and Airflow' (131,268 recipients, 130,936 delivered) and 'Product Shipping with AI: from idea to real users' (131,415 recipients, 131,037 delivered). A Deliverability Attention panel lists a complaint with the address blurred](https://substackcdn.com/image/fetch/$s_!5-u8!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Ffbbc796a-aab0-4f5f-a315-93d273991753_1404x796.png)](https://substackcdn.com/image/fetch/$s_!5-u8!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Ffbbc796a-aab0-4f5f-a315-93d273991753_1404x796.png)

The Relay dashboard for the newsletter - three weekly issues sent to about 131,000 subscribers each, with delivery issues and complaints in one place

Relay now runs email for all DataTalks.Club services. The clients use the HTTP API to submit a task, get the task ID and check the status of the task.

[![DataTalks.Club Weekly #304 from November 23, 2026 in a Gmail inbox, with the subject 'Product Shipping with AI: from idea to real users', an Unsubscribe link next to the sender, the DTC logo, a short summary of the week and a sponsored block](https://substackcdn.com/image/fetch/$s_!1TrO!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F1d99780f-c255-40fc-a98c-fe2bccf73bd0_1094x620.png)](https://substackcdn.com/image/fetch/$s_!1TrO!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F1d99780f-c255-40fc-a98c-fe2bccf73bd0_1094x620.png)

DataTalks.Club Weekly #304, sent on 23 November 2026 through Relay instead of MailChimp

MailChimp has a convenient Drag&Drop interface for designing emails, but Relay has an API and a CLI. This means my agents can prepare the newsletter, and I only need to check the results.

## **Slido**

![Slido logo: a green circle with a white s next to the word slido in green](https://substackcdn.com/image/fetch/$s_!bvUL!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F44d15a4d-fb9b-44bc-b098-577838b7ce1e_476x174.png)

I used Slido for Q&A during events, podcasts and course launch streams.

Around September, I got an email from Slido saying that my plan was expiring.

[![Email from Slido: 'Your Slido Engage plan linked to your account expires today. To continue using Slido, simply go to your account and renew your plan now.' with a Renew now button and a note that the account will not renew automatically](https://substackcdn.com/image/fetch/$s_!mJfu!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F02dbc195-afb0-4cd4-bc0b-81e6e56cbf48_568x490.png)](https://substackcdn.com/image/fetch/$s_!mJfu!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F02dbc195-afb0-4cd4-bc0b-81e6e56cbf48_568x490.png)

The email from Slido that prompted me to clone it

I thought, “It’s just a page with a QR code and a list of questions”. I opened Claude and one hour later I had a replacement. It was the easiest service to replace.

I called it [DataQnA](https://github.com/DataTalksClub/dataqna). It works in the same way as Slido: attendees join a room, ask and upvote questions. I answer the top-ranked ones.

[![YouTube stream 'Production AI Agents for Generative Media: Office Hours Week 2' showing the DataQnA presentation view: a QR code and the join link qna.dtcdev.click/r/production-ai-agents-for-generative-media on the left, and a list of attendee questions ranked by upvotes on the right, each with answer buttons. A 'Marked answered - Undo' toast is visible, with '+5 more in the queue' and a footer with Undo, Spotlight, QR code, Dark and Fullscreen controls. Alexey's webcam is in the corner](https://substackcdn.com/image/fetch/$s_!C038!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Fdc672d5f-49e6-4a27-a408-86f090f0f81b_1004x710.png)](https://substackcdn.com/image/fetch/$s_!C038!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Fdc672d5f-49e6-4a27-a408-86f090f0f81b_1004x710.png)

DataQnA during office hours for the Production AI Agents for Generative Media course - the room link and QR code stay on screen, questions are sorted by upvotes, and “answered” can be undone

Yes, it’s a 100% clone of Slido, but with better integrations. As with Relay, I made sure it has an API, so I can fully automate the process of creating and archiving rooms there.

## **Zapier**

![Zapier logo: an orange underscore followed by the word zapier in black](https://substackcdn.com/image/fetch/$s_!0zy-!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F63ec56d0-ce30-432f-8107-f05f31302e40_298x78.png)

I used Zapier a lot for automating many parts of DataTalks.Club operations. I started using it in 2020 and I got very excited about all these automations. But soon I discovered that I hit the plan limits very quickly, so I had to scale it down.

I still used it for many things, including:

* Reposting new YouTube videos to the announcements channel
* A /todo command in my Telegram group that created a row in a Google spreadsheet
* Multiple invoice automations that saved invoices to Dropbox for my bookkeeping reports

I tried to replace Zapier multiple times, but with no luck: other services in this space cost roughly the same, and self-hosting open-source tools like n8n would be $30 per month anyway.

But in July 2026 I decided to ask my agents to reimplement Zapier. I’m very creative with names, so I called the alternative [Dapier](https://github.com/DataTalksClub/dapier).

I knew that renting a server for hosting it would cost money, so I decided to run it completely serverless.

[![Dapier workflow designer for 'Email to invoice → Merge PDFs, DataOps +2 more' in Canvas mode. The flow starts with 'Email arrives' (route equals invoice), then a Python code step, then an IF/ELSE condition on has_attachment, branching to a Date/time step and another Python code step. The side panel shows the email trigger and sample fields such as trigger.from, trigger.subject, trigger.s3 and trigger.dkim_signatures. Buttons for Duplicate, Test run, Publish draft and Revert, and a Canvas/YAML switch](https://substackcdn.com/image/fetch/$s_!6QHz!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Fdfbb08e3-8438-49ca-b84a-27dc60395e9b_1176x780.png)](https://substackcdn.com/image/fetch/$s_!6QHz!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Fdfbb08e3-8438-49ca-b84a-27dc60395e9b_1176x780.png)

The invoice workflow in the Dapier designer - an email trigger, Python code steps and a condition. The same workflow can be edited as YAML

All my Zapier automations now run through Dapier. I also integrated it with Relay, so I could build email automations too.

[![Two Slack messages side by side from the YouTube app. Left, with the Zapier icon: 'New video on our YouTube channel! Building an AI Platform: SDK Design, Model Routing, Vector Search & Evals' with a link and the video preview. Right, with a tomato icon for Dapier: 'New video on our YouTube channel! Navigating the Maze of Production Machine Learning' with a link and the video preview](https://substackcdn.com/image/fetch/$s_!9PVt!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F2a796063-7cb8-4af8-a9ec-ec24c072837e_940x420.png)](https://substackcdn.com/image/fetch/$s_!9PVt!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F2a796063-7cb8-4af8-a9ec-ec24c072837e_940x420.png)

The new-video post in Slack: sent by Zapier before (left) and by Dapier now (right)

Since I’m not restricted by Zapier’s limits, I can automate much more than previously:

* Automating Telegram messages
* Monitoring all AI and Data newsletters to see if there’s a new potential sponsor
* Forwarding emails to my coding agents, so they can work on them

And I can add my own integrations easily, like:

* When a Zoom call ends, trigger a coding agent on my Hetzner server
* Make a routing decision based on [Jev](https://aishippingblog.com/p/jev-a-decision-model-that-does-not)
* Extract everything from invoices and put it into our accounting system
* Save leads to our internal CRM

In total, Dapier has 18 trigger connectors and 105 actions across about a dozen services and my own tools.

Dapier also has a CLI, which lets me do a lot of ad-hoc automations directly from my terminal:

* Sending and reading emails via Gmail
* Sending and reading messages in Slack
* Pulling data from Zoom
* Publishing social media posts
* Getting files from GDrive and Dropbox

## **Calendly**

![Calendly logo: a blue C-shaped icon next to the word Calendly in blue](https://substackcdn.com/image/fetch/$s_!qD6x!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Fe6fdb065-55ff-4aa3-b260-e5bbf0f0fb7b_414x118.png)

Calendly is a very convenient tool for booking calls with sponsors, collaborators and AI Shipping Labs members.

A few months ago I needed to configure something in Calendly and saw that it would renew in May 2027. Inspired by the Slido rewrite, I cancelled my Calendly subscription and replaced it with [personal-scheduler](https://github.com/alexeygrigorev/personal-scheduler).

It has multiple public booking links, integration with Google Calendar and Zoom via Dapier, and runs on AWS Serverless.

[![personal-scheduler booking page 'DataTalks.Club - General Chat', hosted by Alexey Grigorev, 30 min, online meeting, confirmed instantly on the host's calendar. A timezone selector set to Europe/Berlin, a December 2026 calendar with dots on days that have open times, a 'Next available day' button, and available times 11:00, 11:30, 14:00 and 16:00 for Tuesday, December 15. A 'Your details' panel on the right says no time is selected yet](https://substackcdn.com/image/fetch/$s_!hvSI!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F34922a6f-9b79-4298-865c-8b299d44d444_1282x778.png)](https://substackcdn.com/image/fetch/$s_!hvSI!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F34922a6f-9b79-4298-865c-8b299d44d444_1282x778.png)

The personal-scheduler booking page that replaced Calendly - pick a day, pick a time, and the meeting is confirmed on my calendar

It wasn’t as straightforward to clone as Slido, but after a few iterations it was working. And now it’s integrated into the AI Shipping Labs platform, so the community members can book a call with me.

## **DocuSign**

![DocuSign logo: a red and purple overlapping square icon next to the word docusign in black](https://substackcdn.com/image/fetch/$s_!sshF!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F9794235a-96a1-4f42-a798-2391cad6cbf9_466x118.png)

I used DocuSign for freelancer agreements and sponsor contracts. I don’t need to do it regularly, but I was still paying for the DocuSign subscription. I’d very much prefer volume-based pricing instead of a subscription, so I was already shopping for an alternative, but then I realized that it’s not that difficult to build an alternative.

In the EU there’s a regulation on electronic signatures called eIDAS.

In the simplest form, the signer gets a one-time link to their email and clicks “Sign”. It’s legally recognized and that’s enough for freelancer agreements and sponsor contracts. All you need to do is keep track of who signed, when, and that the document didn’t change afterwards.

So I asked AI to implement it and it’s been integrated into my ops platform since early November.

## **Trello**

![Trello logo: a blue board icon next to the word Trello in blue script](https://substackcdn.com/image/fetch/$s_!-Pnq!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F768f916e-6b0c-4468-b3ef-1ff4940fd4ff_558x173.png)

All the operational work in DataTalks.Club was managed in Trello. For every newsletter, podcast, webinar and book of the week event, we created a card from a template and moved it through the stages of the process.

[![DataTalks.Club Trello board with columns Templates (11), Preparation (8), Announced (1), After event (0) and Done (105). Template cards for the weekly newsletter, book of the week, podcast and webinar; cards like '[Podcast] 2026-SEP-07 - Topic - Brett Coleman', '[Webinar] 2026-SEP-15 - Topic - Irina Krotova' and '[Newsletter] Weekly email #311 (11 JAN 2027) - Snowplow' with checklist counts such as 8/42 and 0/15](https://substackcdn.com/image/fetch/$s_!EPor!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F08b4a407-c6ee-4da9-8123-3527566de1b4_1424x632.png)](https://substackcdn.com/image/fetch/$s_!EPor!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F08b4a407-c6ee-4da9-8123-3527566de1b4_1424x632.png)

The DataTalks.Club Trello board: template cards on the left, then each event moving from Preparation to Done

Inside each card, we have a description with links to the process documents and a bunch of checklists.

Trello is great, but I didn’t like that I had to go through each card to tick the tasks. I wanted to have one work queue that was coming from all the cards, plus some ad-hoc tasks on top of that.

I attempted to do it multiple times. My first more-or-less successful attempt was called “DataTasks for DataTalks” and I described it in [I Built an AI Agent Team for Software Development and Tested on 5 Real Projects](https://aishippingblog.com/p/i-built-an-ai-agent-team-for-software). Eventually I merged it with my system for managing the process documents, and added bookkeeping, CRM and other things on top. Now all the DataTalks.Club operations are run in this system. I call it [DataOps](https://github.com/DataTalksClub/dataops).

Like all the other tools, DataOps has an API and a CLI, so it integrates easily with the rest of the tools via Dapier, and my agents can use it for running day-to-day ops.

[![DataOps Work Queue filtered to one assignee, showing 25 of 64 actionable tasks, most urgent first. Filters for Assignee, Needs (any resource) and Browser (any execution need). Each row shows where the task comes from (a workshop, a newsletter issue, a podcast, a sponsor or a course cohort launch), the task itself, notes like 'Waiting for Alexey', and how late it is](https://substackcdn.com/image/fetch/$s_!PUAK!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F02c22e2c-08b5-48e8-ae34-1451fc722a4d_1406x792.png)](https://substackcdn.com/image/fetch/$s_!PUAK!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F02c22e2c-08b5-48e8-ae34-1451fc722a4d_1406x792.png)

The DataOps work queue: every open task from every card in one list, most urgent first

The CRM data from Airtable moved here too.

## **Services I can’t replace**

There are services that I can’t easily replace.

One of them is Loom. It’s a video recorder: I record a video, and immediately get a link that I can share with others. I use it for recording videos for my courses.

I’m not happy with it, so I wanted to create my own. But when I calculated how much I’d pay for storing the videos and for CDN, I decided to keep Loom. A good CDN turned out to be more expensive than the money I pay for the subscription. Perhaps I can automate it with YouTube integration, but it’s not straightforward and can get me banned.

Zoom is another one. Zoom is reliable and everyone has it, and I use it a lot too. Building it would take ages. There are alternatives, but they cost around the same.

I’m also paying for Google Workspace for 3 DataTalks.Club accounts. I can’t vibe-code that.

Finally, I pay $720/year for Meetup. Yes, it’s not cheap, but they make it possible for people to discover our events without me promoting them.

And I pay for all that AI work, so all the money I save goes to Anthropic, OpenAI, Grok, Gemini, Z.ai, and OpenCode.

[![Hand-drawn slide: a sad stick figure labeled 'Me (still not rich)' next to a line chart where money goes down from €10,000 in January to below zero in August](https://substackcdn.com/image/fetch/$s_!kG4o!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F881d99d4-a7d1-4f57-84ae-01624961f854_1080x602.png)](https://substackcdn.com/image/fetch/$s_!kG4o!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F881d99d4-a7d1-4f57-84ae-01624961f854_1080x602.png)

A slide from my talk [“Scaling AI Agent Teams Without Quality Compromises”](https://www.youtube.com/watch?v=RQuBX3OTiT4)

## **Costs**

All the subscriptions I replaced roughly add up to €9.8k per year. Most of it was MailChimp, but others contributed too.

The replacements are free\* - with an asterisk. I have to host them somewhere.

This is how much I pay for that:

* AWS SES - $60-85/month
* AWS (without SES) - $38/month
* Relay’s VPS - €35/month

That’s about €130-145 per month, or €1,600-1,750 per year.

Here’s the breakdown of the AWS costs:

* DynamoDB is the biggest expense: about $15/month
* Encryption keys and CloudWatch alarms cost a few dollars each
* Lambda cost $0.02 for the whole of November
* API Gateway cost $0.39
* The domain costs $3 per year, and its DNS zone $0.50 per month

Relay is not on AWS. I rent two private servers that together cost €70.44/month. These servers also run the DataTalks.Club and AI Shipping Labs websites, so I count only half of it as Relay’s cost.

Moving DataTalks.Club and AI Shipping Labs from AWS to private servers is another story that helped me save $400/month. I’ll write about it soon too.

## **The downside: it’s my infrastructure now**

I save a lot of money, but I have to deal with all this infrastructure and with the surprises that come with it.

These services are essential for running DataTalks.Club as a business, so I have to make sure they are functioning. That means constant monitoring and fixing things when they break. Agents make it easier though, and a small delay if something is down is not the end of the world.

There are also surprises. On 16 November, AWS cost $8.66 instead of the usual $1. I was testing Relay to make sure we can send emails fast. We sent 60,000 emails, but the inbox was monitored by Dapier and triggered 60,000 automations. So that was a lot of writes and reads to DynamoDB.

An extra $7.66 is not a big deal, and it could have been worse. But because I’m managing my infra for these services, I should be more careful and monitor usage to avoid future surprises.

As I was writing this article, I asked Claude if we can optimize how we use DynamoDB. It’s now being fixed. If I don’t do this, $2 here and $3 there will amount to $500/month that will be difficult to untangle.

[![Terminal output from the agent's investigation: a table of DataOps fixes with savings per month and effort - guest-intake jobs about $1.8 (small), sponsor CRM half-price reads about $1.7 (one line), sponsor CRM index by record type about $2.5-3 total (medium), tasks page cursor and lightweight search about $1.5-2 (medium) - followed by a note that together this would bring DataOps from about $10 to roughly $2-3 a month](https://substackcdn.com/image/fetch/$s_!gs4a!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Fa4311eba-2c1b-4313-a6ef-08dc12131b06_948x506.png)](https://substackcdn.com/image/fetch/$s_!gs4a!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Fa4311eba-2c1b-4313-a6ef-08dc12131b06_948x506.png)

The agent’s summary of the DataOps fixes and how much each one saves

## **Keeping apps manageable**

I have to manage a lot of different apps now. Just in this article I mentioned six of them, but there are more. To keep it manageable I have a few shared resources.

[![Image 23](https://substackcdn.com/image/fetch/$s_!zk2l!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F91d8e108-17b2-4971-95ad-90894462e28e_1030x690.png)](https://substackcdn.com/image/fetch/$s_!zk2l!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F91d8e108-17b2-4971-95ad-90894462e28e_1030x690.png)

dakit - my design system for internal tools

The first one is [dakit](https://github.com/DataTalksClub/dakit) - the design system for all my internal tools. It has design tokens, base styles, a small set of components and guidelines.

Initially all my apps were different, so I spent a lot of time polishing the designs for each. Eventually I combined that into one design system, and all new projects use it for their UI.

[![Image 24](https://substackcdn.com/image/fetch/$s_!YLJK!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Fbc963575-9510-4b41-9a50-1c682bca6c59_480x328.png)](https://substackcdn.com/image/fetch/$s_!YLJK!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Fbc963575-9510-4b41-9a50-1c682bca6c59_480x328.png)

Authorizing dapier CLI using the common auth flow

Another one is the shared single sign-on service that I use for all the apps. I can log in only using a Google account from a verified `@datatalks.club` address. It has two parts: the web part for signing in and the device flow part for making sure I can authenticate all the CLI tools.

## **Saving money and time**

I started replacing these tools because I wanted to save money. But now all these tools are a part of one flow, so I’m also saving a lot of time.

If you’re paying for a SaaS subscription, check if it’s something you can replace. That’s actually quite fun.

I do realize that it’s very a difficult time for online businesses now. Anyone with access to AI can rebuild an app in one afternoon, unless it has a real moat, like infra that’s expensive to run (Loom), network effect and reliability (Zoom), or access to the community (Meetup). If you’re running a business, think what your moat is.

## **AI Engineering Buildcamp**

[![Image 25](https://substackcdn.com/image/fetch/$s_!VmwP!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F82b6921d-5893-48d4-a254-331cb4e0f7c2_1404x604.png)](https://substackcdn.com/image/fetch/$s_!VmwP!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F82b6921d-5893-48d4-a254-331cb4e0f7c2_1404x604.png)

Today is Black Friday, so everyone is running discount campaigns. So I’ll do the same.

If you want to learn more about building AI agents, I teach that in my course [AI Engineering Buildcamp: From RAG to Agents](https://maven.com/alexey-grigorev/from-rag-to-agents). It covers RAG, agents, evaluation and monitoring with real code, and you finish with your own end-to-end project.

For Black Friday, use code “BF” to get 30% off.

[Enroll now to save 30%](https://maven.com/alexey-grigorev/from-rag-to-agents)
