---
title: "AI Migrated My Apps from AWS to Bare Metal and Now I Pay 70% Less"
subtitle: "How I migrated from AWS to Contabo from my phone while travelling in China"
---

On October 21, I received an email from AWS saying that I had spent more than $500. My cloud bill was growing more and more, and at some point I decided to do something about it.

I have a few projects and until October, they all ran on AWS.

Among other things, I had there:

- The [DataTalks.Club course management platform](https://courses.datatalks.club/)
- The [AI Shipping Labs](https://aishippinglabs.com/) website
- The new version of the DataTalks.Club website
- Relay, our replacement for Mailchimp

<figure>
  <img src="../../assets/images/aws-to-contabo-coolify/aws-budget-500-alert.png" alt="AWS Budgets email: the actual cost for the monthly-total-500 budget exceeds $500.00 for the current month. Budget type Cost, budgeted amount $500.00, alert type ACTUAL, threshold greater than $500.00, actual amount $503.61, with a Go to the AWS Budgets dashboard button">
  <figcaption>AWS Budgets alert - October spend across both accounts passed the $500 budget</figcaption>
  <!-- Screenshot received on 27 November 2026. Final Cost Explorer data puts the crossing on October 19 (org cumulative $506.60) -->
</figure>

Each of these apps had both dev and prod environments. I used ECS as the container orchestrator for running these apps and RDS as the managed database.

With this setup, each app cost about $160 per month on average. I took the October 1 to 21 bill of the main account, scaled it to a full month and split it across the four apps.

This is what each app cost per month:

- Database (RDS): $57
- Load balancer: $23
- Containers (ECS and EC2): $15
- NAT gateway, storage and other EC2 costs: $10
- Public IPv4 addresses: $7
- WAF, secrets and keys: $9
- AWS support plan: $11
- Tax: $26

I moved all this to 2 VPS servers, costing €35 per month each, or €70 in total.

From the alert and the decision to leave AWS to the completed migration, it took two days.

I was also travelling - on that day we landed in Zhangjiajie in China, and most of the time I was enjoying the views in the national park.

<figure>
  <img src="../../assets/images/aws-to-contabo-coolify/zhangjiajie-oct-22.jpg" alt="A misty valley in Zhangjiajie National Forest Park: tall sandstone cliffs covered in trees rise above a forest, with a clear stream running over rocks in the foreground">
  <figcaption>Zhangjiajie National Forest Park on October 22, while the agents were moving the apps</figcaption>
  <!-- Photo received on 27 November 2026, taken 2026-10-22 (PXL_20261022_045621563). EXIF/GPS stripped -->
</figure>

Maybe you remember my post about agents deleting my database. A lot of things happened since then and I had a lot of trust in my production system. I wouldn't call it 100% bulletproof, but I was very certain that if things go wrong, I can bring everything back. It wasn't seamless but went pretty well.

In this post, I want to share how I did it:

- Looking for hosting
- Using a container management system
- Moving one app at a time
- Cleanup
- Observability
- All incidents that happened


## Cost analysis

I have two AWS accounts:

- main - I use it for production, and it accounted for $450 out of $500
- sandbox - for experiments and internal tools, accounted for the remaining $50

I was surprised that sandbox cost that much because I only run serverless stuff, so first I wanted to figure out what was running there. Out of $50, $10 went to KMS and $5 to Secrets Manager. Some of these keys were left there after broken deploys and were just sitting there. I cleaned them and moved the rest to my own secret manager. 

Next I looked into the production account. With $455.50 for October 1 to 21, AWS was projecting $650-$700 per month.

So I tried to understand the breakdown of this $455.50.

The main drivers were:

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

I started checking where each of these lines was coming from.

Public IPv4 was $20. Each public IP costs $3.60/month and I had 8 of them: for load balancers, a NAT gateway and a bastion host to connect to my VPC.

Business Support+ comes from the night [I dropped our production database](https://aishippingblog.com/p/how-i-dropped-our-production-database). I upgraded to get faster help from AWS and for now I still keep it.

Each service contributed a lot. I didn't pay a lot for ECS containers, about $53 per month for all apps. But we add load balancers, public IP addresses, firewall and secrets on top, and it becomes about $200 per month. And of course we also need RDS, which is an additional $230 per month.

Also when I dropped the database, I made sure I have backups in all possible places. One of these places was S3. Every day I'd create an RDS snapshot and then export it to S3, which cost around $1 per day or $30 per month.

## The first steps

I didn't initially plan to move to bare metal, but I noticed that there are a lot of things that were adding up. So I wanted to remove them.

So I gave my agents this task:

1. Move all secrets into one shared Secrets Manager setup on the main account
2. Find a cheaper managed database provider instead of AWS RDS
3. Replace the three load balancers with one nginx server
4. Find out how to cut the snapshot export price

The load balancers were quite annoying. I needed them for zero-downtime deployment: when I roll out a new version, ECS would spin up a new container, wait till it becomes healthy, and only then route traffic to it. After that it can safely kill the container with the previous version.

But apart from that, there was no load to balance, and each one cost about $30 per month. I had 3, so it was about $90 per month. Plus each load balancer also needs public IP addresses, one per availability zone, which adds about $7 per month for each. Very annoying.

So I thought: what if we replace them with a single nginx server?



## Bare metal

At the same time, I remembered reading about 37signals, the company behind Basecamp and HEY. They moved from the cloud to their own servers and [expect to save more than $10 million over five years](https://world.hey.com/dhh/our-cloud-exit-savings-will-now-top-ten-million-over-five-years-c7d9b5bd).

I had some concerns about managing the database myself.

And actually I realized that I pay only about €30 per month for my dedicated server on Hetzner. It has an AMD Ryzen 5 3600 with 6 cores and 12 threads, 64 GB of RAM and two 512 GB NVMe disks.

It's quite a powerful machine - much better than the containers I used for hosting the apps. So I asked AI if all these services would fit a machine like that. It said yes, with room to spare.

My main concern with bare metal was running the database for that, but then I realized that if I do regular backups myself and periodically check that these backups work, it doesn't really matter if I host the database myself or pay somebody to manage it.

So I decided to explore the bare metal option.

The problem was that I rented this machine in January 2026 and pay about €30 per month for it. You can't find prices like that anymore. I definitely didn't want to pay Y/mo (current price), so I wanted to find a cheaper alternative.

So I asked the agents to look for hosting alternatives. I created a Revolut card with a limit of €100 per month and gave them a task - find two machines with 64 GB RAM each with a budget of €70-80. If it was 4 machines with 32 GB each, it would also work for me.

I went to bed and asked the agents to be ready by the next morning, China time.

In the end, they picked two Cloud VPS 16 instances from [Contabo](https://contabo.com/), each with 16 cores and 64 GB of RAM. The promo price was about €29.60 each, and the total came to €70.44 per month including VAT.

This price already includes the machines and IP addresses, so I didn't need to pay for anything extra like load balancers.

Technically, these are virtual servers, not bare metal. But the billing works the same way: I pay a fixed monthly price for the whole machine.


## Coolify

I needed a way to manage the applications the same way Kubernetes or ECS do: I have the Docker images and the container manager take care of deploying and serving them.

I didn't want to use Kubernetes because it felt like an overkill for what I wanted, so I started searching for an alternative.

AI suggested a few options and I decided to go with [Coolify](https://coolify.io/). Coolify is an open-source, self-hosted platform for deploying apps. It runs Docker containers and puts a Traefik reverse proxy in front of them, which handles routing and TLS certificates - this is what ELBs were doing for me in AWS.


I asked the agents to install Coolify and connect two servers in a private network, so I didn't have to expose the database externally. While I was having breakfast in the morning, the agents finished the initial setup, with each app running in staging and a database container for each. ECR was replaced with GitHub Container Registry.

The apps were running but had no data. 

## The migration

The plan was to migrate the apps in order:

- First move Relay, which I wasn't using often back then
- Then move AI Shipping Labs, which has less traffic
- And then finally move the course management platform, which has more traffic than all the other apps

For each app, the plan was to:

- Get the data out of RDS
- Load it into the new database
- Make sure the app is healthy
- Update the CloudFront origin to point to the new server
- Stop the ECS services
- Keep the RDS instances for some time as a backup plan
- Create the final RDS snapshot
- Delete the RDS and the rest of the infra

Relay didn't have a lot of data to migrate, so it was a good way to test that it worked. The rest went well too, so later that day we switched all DNS and CloudFront for the apps to Coolify's Traefik on Contabo. All three came up healthy.

When everything was healthy, we removed:

- All the Application Load Balancers
- The public IPv4 addresses
- The NAT gateway and the course-management bastion


## Observability

For the course management platform I used CloudWatch for monitoring, but since the services were off AWS, I wanted to replace it with a small monitoring stack.

First the agents recommended the usual Grafana + Prometheus + Loki + ... setup. That seemed like an overkill - each of these tools would be a separate container, and I didn't see the point in that.

So I asked AI to implement a simple one-container approach, and it used VictoriaMetrics, VictoriaLogs, and configured Vector to ship logs and metrics into them. I use vmui for day-to-day checks. I put all the setup into [alexeygrigorev/coolify-observability](https://github.com/alexeygrigorev/coolify-observability).

If there are problems, I get an alert to my email, but my agent also gets a copy. Then the agent wakes up and fixes it. It was especially useful on the first days when the apps weren't working properly and it would immediately react to the problems and stabilize the setup.

## Backups

I learned the hard way that having data backups is important.

I have a regular backup job that takes the entire database dump and saves it to S3. Between the dumps, all the inserts are tracked too, so if I wanted to recover a database at a particular point in time, I'd take the backup, and then replay all the changes that happened since the snapshot.

If a backup job doesn't get triggered or the number of rows in the export is too little, the monitoring system detects it and fires an alert.

I also learned that thinking that you have a backup is not enough, you also need to make sure that these backups can be used.

So there's another job that I run weekly: we check how long it takes to restore a Postgres dump. On real data, it takes about 26 seconds.

If this job doesn't get triggered, the monitoring system detects that too and fires an alert.

## Problems

It didn't go seamlessly and there were some problems. But because there was a feedback loop (alert -> dev agent), most of these problems were solved before I even noticed them.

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

But there were two noticeable problems where I had to intervene. The first was that the websites were serving dummy data for some time. Luckily I noticed that, and asked to fix it. But the users noticed it too and I had a few emails asking about missing data.

Another one was the deployment. It wasn't zero-downtime: initially when we deployed I'd get 503 alerts and the dev agent would dismiss them, saying it was a deployment. So I asked for a proper zero-downtime setup like we had with ELB and ECS, and then it stopped happening.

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

Also, now I regularly send the newsletter via SES, which adds $13 on these days.

On a regular November day, the main AWS account costs about $3.78. Together with Contabo, that's about $6.38 per day, compared with $17.25 per day before the move.


## My AWS bill

I'm writing this article on November 26, and Cost Explorer shows $216.16.

This is the breakdown:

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


Business Support+ costs $29/month. I'm still thinking if I should keep it or not, but because AWS SES is critical for DataTalks.Club (we have our newsletter there!), I believe I should keep it in case I run into some problems with SES.

Also, I have to pay for RDS backups. I was very obsessed with creating backups - you'd be too if you dropped a production database. So obsessed that I created literally undeletable RDS backups. Some of these backups have a 90-day retention policy, and that costs around $1.27 per day. The latest ones are from October 22, so I'll have to pay for them until January 20 when they expire.

Route 53, the AWS DNS service, also grew. Until November 10, it cost about $0.40 per day, almost all of it for DNS queries. The queries cost the same before and after the move. On November 11, we added Route 53 health checks, which check from AWS that our sites respond. They cost about $0.67 per day, so Route 53 now costs between $1.00 and $1.40 per day.

I'll keep using AWS for:

- SES for sending email, and the SQS queues that Relay uses for SES webhooks
- An S3 bucket for Coolify database backups
- Route 53 DNS and the CloudFront distribution in front of Relay


## Results

Now on a regular day, my bills went down from $17.25 to about $3.78 on AWS plus $2.60 for Contabo. That's $6.38 per day in total, a 63% reduction.

I also did most of this work from my phone by talking to my dev assistant. The assistant can connect to my Hetzner and create an agent session there, and then watch it complete. It can also receive email, including alerts, and quickly iterate. Setting the alerts from the very beginning and making the agent handle them was one of the most important parts of making this migration possible. 

And I had a lot of certainty in my backups. I was very certain I can recover my data if things go wrong, so I was not afraid to let agents handle this completely when I didn't even have access to my computer, and the phone internet connection was great too. In the worst case, I'd re-route the traffic back to AWS and finish the migration when I'm back home in front of the computer. But I didn't need any of that and the migration went smoothly. Most of you didn't even notice any changes.

