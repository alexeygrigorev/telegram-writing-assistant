---
title: "AI Migrated My Apps from AWS to Bare Metal and Now I Pay 63% Less"
subtitle: "How I moved from AWS to Contabo from my phone while travelling in China"
---

On October 21, I received an email from AWS saying that I had spent more than $500. My cloud bill was growing more and more, and on that day I decided to do something about it.

Prior to that day, most of my apps were running on AWS. Among other things, I had there:

- The [DataTalks.Club course management platform](https://courses.datatalks.club/)
- The [AI Shipping Labs](https://aishippinglabs.com/) website
- The new version of the DataTalks.Club website
- Relay, our replacement for Mailchimp

<figure>
  <img src="../../assets/images/aws-to-contabo-coolify/aws-budget-500-alert.png" alt="AWS Budgets email: the actual cost for the monthly-total-500 budget exceeds $500.00 for the current month. Budget type Cost, budgeted amount $500.00, alert type ACTUAL, threshold greater than $500.00, actual amount $503.61, with a Go to the AWS Budgets dashboard button">
  <figcaption>AWS Budgets alert - October spend across both accounts passed the $500 budget</figcaption>
  <!-- Screenshot received on 27 November 2026. Final Cost Explorer data puts the crossing on October 19 (org cumulative $506.60) -->
</figure>

With this setup, each app cost about $160/month, with approximately this breakdown per service: 

- Database (RDS): $57
- Load balancer: $23
- ECS and EC2: $15
- NAT gateway and other EC2 costs: $10
- Public IPv4 addresses: $7
- WAF, secrets and keys: $9
- AWS support plan: $11
- Tax: $26

I moved all of them to 2 VPS machines, costing €35/month each (including VAT), or €70 in total.

I was also travelling - the day before we landed in Zhangjiajie in China, and most of the time I was enjoying the views in the national park. I was doing it entirely from my phone using AI. 

<figure>
  <img src="../../assets/images/aws-to-contabo-coolify/zhangjiajie-oct-22.jpg" alt="A misty valley in Zhangjiajie National Forest Park: tall sandstone cliffs covered in trees rise above a forest, with a clear stream running over rocks in the foreground">
  <figcaption>Zhangjiajie National Forest Park on October 22, while the agents were moving the apps</figcaption>
  <!-- Photo received on 27 November 2026, taken 2026-10-22 (PXL_20261022_045621563). EXIF/GPS stripped -->
</figure>

In this post, I want to share how I did it:

- Cost analysis
- Looking for cheap hosting
- Using a container management system
- Moving one app at a time
- Observability
- All incidents that happened

Yes, I used AI for this migration and AI had access to my production environment. 

I know better than anyone what can go wrong when you do it: in February 2026, I [accidentally deleted a production database](https://aishippingblog.com/p/how-i-dropped-our-production-database) during a Terraform migration with Claude.

But a lot of things happened since then. By October I had a lot of trust in my production system. I wouldn't call it 100% bulletproof, but I had backups in all possible places and I was certain that I can recover the data if things go bad.

In the end it went pretty smooth and was over in 2 days.


## Cost analysis

I have two AWS accounts:

- main - for production, it accounted for $450 out of $500
- sandbox - for experiments and internal tools, accounted for the remaining $50

I was surprised that sandbox cost that much because I only run serverless stuff. So first I wanted to figure out what was running there. Out of $50, $10 went to KMS and $5 to Secrets Manager. Some of these keys were left there after broken deploys and were just sitting there. I cleaned them and moved the rest to my own secret manager. 

Next I looked into the production account. With $455.50 for October 1 to 21, the main drivers of the cost were:

- RDS: $160
- Elastic Load Balancing: $64
- ECS Fargate containers: $37
- AWS Business Support+: $32
- EC2-Other: $27
- Public IPv4 addresses: $20
- WAF (web application firewall): $11
- Secrets Manager: $11
- EC2 instances: $7
- KMS: $3
- + Tax: $73

<figure>
  <img src="../../assets/images/aws-to-contabo-coolify/october-aws-bill.png" alt="Pie chart of the main AWS account for October 1 to 21, 2026, $455.50 in total: RDS databases $159.67 (35%), tax $72.73 (16%), load balancers $63.50 (14%), containers on ECS and EC2 $43.42 (10%), Business Support+ $31.61 (7%), NAT and other EC2 $27.16 (6%), public IPv4 $19.59 (4%), everything else $37.82 (8%)">
  <figcaption>Where the October AWS money went: the containers running the apps were only 10% of it</figcaption>
</figure>

It was only 2/3 of the month and AWS was projecting $650-$700 by the end of October.

I started checking where each of these lines was coming from.

Public IPv4 was $20. Each public IP costs $3.60/month and I had 8 of them: for load balancers, a NAT gateway and a bastion host to connect to my VPC.

Business Support+ comes from the night [I dropped our production database](https://aishippingblog.com/p/how-i-dropped-our-production-database). I upgraded to get faster help from AWS and for now I still keep it.

I didn't pay a lot for ECS containers ($53/month for all apps), but with load balancers, public IP addresses, firewall and secrets on top, it becomes about $200 per month. And of course we also need to keep data somewhere, which adds $230/month.

When I dropped the database, I made sure I had backups in all possible places. One of these places was S3. Every day I'd create an RDS snapshot and then export it to S3, which cost around $1 per day or $30/month.

## The first steps

The first thing I noticed was that a lot of things were adding up. I wanted to remove them.

So I gave my agents a task:

1. Move all secrets into one shared Secrets Manager setup on the main account
2. Find a cheaper managed database provider instead of AWS RDS
3. Replace all the load balancers with a single nginx server
4. Find out how to cut the snapshot export price

The load balancers were quite annoying. I needed them for zero-downtime deployment: when I roll out a new version, ECS would spin up a new container, wait till it becomes healthy, and only then route traffic to it. After that it can safely kill the container with the previous version.

But apart from that, there was no load to balance, and each LB cost about $30 per month. I had 3, so it was about $90 per month. Additionally, each LB needs a public IP address, one per availability zone, which adds about $7 per month for each.

So I decided to replace them with a single nginx server, and AI confirmed that it was a solid idea. 


## Dedicated servers

At the same time, I remembered reading that 37signals, the company behind Basecamp and HEY, moved from the cloud to its own servers and [expected to save more than $2 million per year](https://world.hey.com/dhh/our-cloud-exit-savings-will-now-top-ten-million-over-five-years-c7d9b5bd).

I also rent a dedicated server on Hetzner. It has an AMD Ryzen 5 3600 with 6 cores and 12 threads, 64 GB of RAM and two 512 GB disks. It's quite a powerful machine - much better than the containers I used for hosting the apps. 

<figure>
  <img src="../../assets/images/aws-to-contabo-coolify/hetzner-htop.png" alt="htop on my Hetzner server: 12 CPU threads, 27.5 GB of 62.7 GB memory in use, uptime 92 days, with several agent processes running">
  <figcaption>My Hetzner server in htop</figcaption>
</figure>

So I asked AI if all these services would fit a machine like that. It said yes, with room to spare. And I pay only €30/month for it. 

It was eventually a no-brainer decision to move the apps to a dedicated server.

But my main concern was the databases. I know that running and managing a database is not the easiest task and I have always preferred to rely on a managed service for that. But then I continued thinking about it and concluded that if I do regular backups myself and periodically check that these backups work, it doesn't really matter if I host the database myself or pay somebody to manage it.

So I decided to explore the bare metal option.

The problem was that I rented my server in January 2026. If you check Hetzner now, you won't find prices like €30/month anymore: the same server costs around €70/month. I wanted to find a cheaper alternative.

<figure>
  <img src="../../assets/images/aws-to-contabo-coolify/hetzner-ax41-price.png" alt="Hetzner dedicated server list sorted by price: AX41 with AMD Ryzen 5 3600, 6 cores and 12 threads, 64 GB DDR4, 2x 512 GB NVMe, from 70.21 euros per month including 19% VAT and no setup fee; AX42 with Ryzen 7 PRO 8700GE from 117.81 euros per month">
  <figcaption>The same server on Hetzner today: €70.21/month including VAT</figcaption>
</figure>

So I asked the agents to look for hosting alternatives. I created a Revolut card with a limit of €100/month and gave them a task - find two machines with 64 GB RAM each with the total budget of €70-80. If it was 4 machines with 32 GB each, it would also work for me.

I went to bed and asked the agents to be ready by the next morning, China time.

In the end, they picked two Cloud VPS 16 instances from [Contabo](https://contabo.com/), each with 16 cores and 64 GB of RAM. The promo price was about €29.60 each, and the total came to €70.44 per month including VAT.

Technically, these are virtual servers, not dedicated ones. But it didn't really matter, as long as I pay fixed price for them.


## Coolify

ECS is quite convenient: I build a Docker image, hand it to ECS and it takes care of deploying and serving them.

So I needed a way to do something similar on the new servers. I didn't want to use Kubernetes because it felt like an overkill for what I wanted, so I started searching for an alternative.

AI suggested a few options and I decided to go with [Coolify](https://coolify.io/). Coolify is an open-source, self-hosted platform for deploying apps. It runs Docker containers and puts a Traefik reverse proxy in front of them, which handles routing and TLS certificates - this is what ELBs were doing for me in AWS.

<figure>
  <img src="../../assets/images/aws-to-contabo-coolify/before-after.png" alt="Before and after diagram. Before, on AWS: a separate stack for each app, with a load balancer at $30 per month, an ECS service at about $15 per month and an RDS database at about $57 per month. After, on two Contabo servers running Coolify for €70 per month in total: Traefik replaces the load balancers, app containers replace ECS, and Postgres containers replace RDS">
  <figcaption>On AWS, each app had its own load balancer and database. On Contabo, one proxy serves all four apps</figcaption>
</figure>

I asked the agents to install Coolify and connect two servers in a private network, so I didn't have to expose the database externally. While I was having breakfast in the morning, the agents finished the initial setup, and ran the latest versions of the apps and an empty database for each. ECR was replaced with GitHub Container Registry.

The apps were running but had no data. 

## The migration

Now I needed to migrate the apps. I decided to do them in this order: 

- First move Relay, which I wasn't using often back then
- Then move AI Shipping Labs, which has less traffic
- And then finally move the course management platform

For each app, the plan was to:

- Get the data out of RDS
- Load it into the new database
- Make sure the app is healthy
- Update the CloudFront origin to point to the new server
- Stop the ECS services
- Keep the RDS instances for some time as a backup plan
- Create the final RDS snapshot
- Delete the RDS and the rest of the infra when everything is stable

Relay didn't have a lot of data to migrate, so it was a good way to test that it worked. The rest went well too, so later that day we switched all DNS and CloudFront for the apps to Coolify's Traefik on Contabo. All three came up healthy.

When everything was healthy, we removed:

- All the Application Load Balancers
- The public IPv4 addresses
- The NAT gateway and the course-management bastion


## Observability

For the course management platform I used CloudWatch for monitoring, but since the services were off AWS, I wanted to replace it with a small monitoring stack.

First the agents recommended the usual Grafana + Prometheus + Loki + Tempo + Alertmanager setup, with Alloy to ship the logs. That seemed like an overkill - each of these tools would be a separate container, and I didn't see the point in that.

So I asked AI to implement a simple one-container approach, and it used [VictoriaMetrics](https://victoriametrics.com/), [VictoriaLogs](https://docs.victoriametrics.com/victorialogs/), and configured [Vector](https://vector.dev/) to ship logs and metrics into them. I use vmui, the built-in VictoriaMetrics web UI, for day-to-day checks. I put all the setup into [alexeygrigorev/coolify-observability](https://github.com/alexeygrigorev/coolify-observability).

<figure>
  <img src="../../assets/images/aws-to-contabo-coolify/observability.png" alt="Diagram: app containers send logs and metrics to Vector, which ships metrics to VictoriaMetrics and logs to VictoriaLogs, both inside one container. VictoriaMetrics triggers the alert email to me and the agent">
  <figcaption>The whole monitoring stack: Vector plus one container with VictoriaMetrics and VictoriaLogs</figcaption>
</figure>

Once the stack was installed and alerts configured, I started getting them to my email. But my agent was also getting a copy, waking up and fixing the problem. This feedback loop was especially useful on the first days when the apps weren't working properly. It would immediately react to the problems and stabilize the setup.

<figure>
  <img src="../../assets/images/aws-to-contabo-coolify/alert-loop.png" alt="A loop of four steps: an alert fires from a monitoring rule, an email goes to me and the agent, the dev agent investigates and fixes the problem, and a Coolify deploy puts the fix into production, after which monitoring checks again">
  <figcaption>Alerts go to the dev agent as well as to me, so the fix often starts before I read the email</figcaption>
</figure>

## Backups

I learned the hard way that having data backups is important.

So for the new setup, I have a regular backup job that takes the entire database dump and saves it to S3. Between the dumps, all the inserts are tracked too. If I wanted to recover a database at a particular point in time, I'd take the backup, and then replay all the changes that happened since the snapshot.

If a backup job doesn't get triggered or the number of rows in the export is too little, the monitoring system detects it and fires an alert.

I also learned that thinking that you have a backup is not enough, you also need to make sure that these backups can be used. So there's another job that I run weekly: we check how long it takes to restore a Postgres dump. On real data, it takes about 26 seconds.

If this job doesn't get triggered, the monitoring system detects that too and fires an alert.

<figure>
  <img src="../../assets/images/aws-to-contabo-coolify/backups.png" alt="Diagram: Postgres with four databases is copied off the server in two ways, a nightly full dump and a WAL archive every few minutes, both going to S3 and a Storagebox. A weekly restore drill restores every dump. An alert fires when a copy is too old or a restore fails">
  <figcaption>Two kinds of backups, a weekly restore drill, and an alert when either one goes wrong</figcaption>
</figure>

## Problems

The migration didn't go seamlessly and there were some problems. But because there was a feedback loop (alert -> dev agent), most of these problems were solved before I even noticed them.

I asked the agent to list them, so here they are:

- Healthcheck false alarms on the Coolify primary
- Relay workers kept an old Postgres address
- Alert mail went only to the shared inbox
- SES webhooks stuck after the worker outage
- Deploy from GitHub Actions couldn't reach Coolify
- Coolify deploys return 502/503 errors
- Dead CloudWatch alarms after we deleted RDS
- Backups: keep little on disk, ship the rest off-host
- Website database empty on Contabo
- AI Shipping Labs had no background worker
- Postgres metrics pointed at the wrong target
- The watchdog only proved a fresh TCP connect
- Agent scheduling delayed fixes

I have no idea what most of them even mean, so it's good that they were addressed.

But there were two noticeable problems where I had to intervene.

The first was that the websites were serving dummy data for some time. Luckily I noticed that, and asked to fix it. But the users noticed it too and I had a few emails asking about missing data.

Another one was the deployment. It wasn't zero-downtime: initially when we deployed I'd get 503 alerts and the dev agent would dismiss them, saying it was due to a deployment. So I asked for a proper zero-downtime setup like we had with ELB and ECS, and then it stopped happening.

## The costs before and after

On October 21, Cost Explorer showed about $455.50.

This is the daily cost of the main AWS account around the cutover:

- October 2 to 21, everything on AWS: $17.25 per day on average, between $16.14 and $21.02
- October 22, the cutover day: $8.18
- October 23: $3.52
- October 24 to 31: between $2.36 and $3.74 per day
- November 2 to 26: between $2.58 and $5.40 per day, $3.78 on average

<figure>
  <img src="../../assets/images/aws-to-contabo-coolify/daily-aws-cost.png" alt="Bar chart of the daily cost of the main AWS account from October 2 to November 26, 2026. Before the October 22 cutover, days cost between $16 and $21. After it, most days cost between $2.30 and $5.40, with three grey spikes on November 9, 16 and 23 at $16, $31 and $18 from Relay's email campaigns">
  <figcaption>Daily cost of the main AWS account before and after the move. The grey bars are Relay's Monday email campaigns</figcaption>
  <!-- Rendered from Cost Explorer daily UnblendedCost, main account, queried 2026-11-27. First day of each month left out -->
</figure>

Of course we need to add €70 per month on top of that for Contabo.

Also, now I regularly send the newsletter via SES, which adds $13 on these days. You can read more about it in [I Replaced 6 SaaS Subscriptions with Vibe-Coded Tools](https://aishippingblog.com/p/i-replaced-6-saas-subscriptions-with).

On a regular November day, the main AWS account costs about $3.78. Together with Contabo, that's about $6.38 per day, compared with $17.25 per day before the move.


## My AWS bill

I'm writing this article on November 26, and Cost Explorer for November shows $216.16.

This is the current breakdown:

- SES: $56.77
- RDS backups: $33.03
- AWS Business Support+: $29.00
- WAF: $24.46
- Route 53: $22.33
- S3: $3.76
- KMS: $3.48
- CloudFront: $2.84
- SQS: $2.31
- CloudWatch, Cost Explorer, Secrets Manager, ECR and the rest: about $3.25 together
- + Tax: $34.93

<figure>
  <img src="../../assets/images/aws-to-contabo-coolify/november-aws-bill.png" alt="Pie chart of the main AWS account for November 1 to 26, 2026, $216.16 in total: SES for Relay emails $56.77 (26%), tax $34.93 (16%), RDS backups $33.03 (15%), Business Support+ $29.00 (13%), WAF $24.46 (11%), Route 53 $22.33 (10%), everything else $15.64 (7%)">
  <figcaption>Where the November AWS money goes</figcaption>
</figure>

Business Support+ costs $29/month. I'm still thinking if I should keep it or not, but because AWS SES is critical for DataTalks.Club (we have our newsletter there!), I believe I should keep it in case I run into some problems with SES.

Also, I have to pay for RDS backups. I was very obsessed with creating backups - you'd be too if you dropped a production database. So obsessed that I created literally undeletable RDS backups. Some of these backups have a 90-day retention policy, and that costs around $1.27 per day. The latest ones are from October 22, so I'll have to pay for them until January 20 when they expire.

While I moved a lot of things from AWS, I'll keep using it for:

- SES for sending email
- An S3 bucket for Coolify database backups
- Route 53 DNS and the CloudFront distribution in front of Relay

## CI/CD

A month after the migration, on November 23, I got an email from GitHub. I had used 100% of the 2,000 Actions minutes included in my plan. CI for DataTalks.Club stopped: pull requests couldn't get green checks until the minutes reset on December 1.

<figure>
  <img src="../../assets/images/aws-to-contabo-coolify/github-actions-usage-100-percent.jpg" alt="GitHub Actions Usage alert: You have used 100% of the Actions minutes included for the account. The plan includes 2,000 Actions minutes per month at no extra cost, 2,000 min used / 2,000 min included, usage resets in 9 days on December 01, 2026, with a Manage budgets button">
  <figcaption>GitHub's email on November 23: all 2,000 included minutes used</figcaption>
</figure>

Most of the minutes went to two private repos. One of them runs a Terraform check on 14 folders for every commit of every pull request. Each job takes about 10 seconds, but GitHub rounds every job up to a full minute. And agents push a lot of commits.

I didn't want to pay GitHub for more minutes. Jobs on your own runners don't use the included minutes, so I bought one more Contabo server just for CI. It's a small one - 2 vCPUs, 4 GB RAM and 75 GB of disk. I got it at the Black Friday price, €8.57 per month for 24 months.

Now it runs 23 GitHub Actions runners, one for each repo. Fork pull requests never run on them. There's also a monitor that checks the runners every 5 minutes and restarts the ones that stopped. If a runner stays down or jobs wait in the queue for too long, it sends an alert.


## Results

Now on a regular day, my bills went down from $17.25 to about $3.78 on AWS plus $2.60 for Contabo. That's $6.38 per day in total, a 63% reduction.

I also did most of this work from my phone by talking to my dev assistant. The assistant can connect to my Hetzner and create an agent session there, and then watch it complete. It can also receive emails, wake up to alerts, and quickly iterate. Setting the alerts from the very beginning and making the agent handle them was the most important part of making this migration possible. 

And I had a lot of certainty in my backups. I was very certain I can recover my data if things go wrong. I was not afraid to let agents handle this, even though I didn't even have access to my computer, and the phone internet connection wasn't great too. In the worst case, I'd re-route the traffic back to AWS and finish the migration when I'm back home. But I didn't need any of that and the migration went smoothly. Most of you didn't even notice any changes.

I will describe my dev assistant setup in some future posts, so don't forget to subscribe. 
