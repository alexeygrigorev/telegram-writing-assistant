---
title: "AI Migrated My Apps from AWS to Bare Metal and Now I Pay 70% Less"
subtitle: "How I migrated from AWS to Contabo from my phone while travelling in China"
---

On October 21 I received an email from AWS saying that I had spent more than $500. My cloud bill was growing more and more and at some point I decided to do something about it.

I have a few projects and until October, they all run in AWS.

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

Each of these app had both dev and prod environments. I used ECS as the container orcestrator for running these apps and RDS as the managed database. 

With this setup each service costs around $150/month:

- TODO show the breakdown

I moved all this to 2 VPS servers, costing 35 EUR/months each or 70 in total. 

Between the alert and deciging to move from AWS to migration being compelte it took two days. 

I was also travelling - on that day we landed in Zjanjanjge in China (fix spelling), and most of the time I was enjoin the views in the natural park. 

Maybe you rmember my post about agents deleing my database. A lot of things happened since then and I had a lot of trust in my production system. I wouldn't call it 100% bullet proof, but I was very certain that if things go wrong, I can bring everyting back. It wasn't seamless but went pretty well.

In this post I want to share how I did it. 

- Lookign for a hosting
- Using a container management stystm
- Moving one app at a time
- Cleanup
- Observability
- All incidents that happened 


## Cost analysis

I have two AWS accounts:

- main - I use it for production, and it accounted for $450 out of $500
- sandbox - for experiments and internal tools, accounted for the remaining $50

I was surprized that sanbox costed that much beucase I only run serverless stuff so first I wanted to figure out what was running there. Out of $50, $10 went to KMS and $5 to secrets manager. Some of these keys were left there after broken deploys and were just sititng there. I cleaned them and moved the rest to my own secret manager. 

Next I looked into the production account. With $455.50 for October 1 to 21, AWS was projecting $650-$700 per months.

So I tried to undestand the breakdown of this $455.50.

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

I started checking where each of these lines were coming from. 

Public IPv4 was $20. Each public IP costs $3.60/months and I had 8 of them: for load balancers, a NAT gateway and a bastion host to connect to my VPC.

Business Support+ comes from the night [I dropped our production database](https://aishippingblog.com/p/how-i-dropped-our-production-database). I upgraded to get faster help from AWS and for now I still keep it. 

Each service contributed a lot. Even though I don't pay a lot for ECS containers (TODO figure), we add load balancers, firewal and secrets on top, so it becomes .... And of course we also need RDS, which is additional X. 

Also when I dropped the database, I made sure I have backups in all possible places. One of these places was S3. Every day I'd create an RDS snapshot and then export it to s3, which costed around $1 per day or $30 per month. 

## The first steps

I didn't initially plan to move to bare metal, but I noticed that there are a lot of things that were adding up. So I waned to remove them

So I gave my agents this task:

1. Move all secrets into one shared Secrets Manager setup on the main account
2. Find cheaper managed database provider instead of AWS RDS 
3. Replace the three load balancers with one nginx server
4. Find out how to cut the spanshot export price

The load balancers were quite annoying. I needed them for zero-downtime deployment: when I roll out a new version, ECS would spin a new container, wait till it becomes healthy, and only then route traffic to it. After that it can safely kill the container with the previous verison. 

But apart from that, there was no load to balance, and the cost of each is X TODO (expralopate). I had 3, so it was 3x/month. Plus each ELB also needs a public IP address, so it would add Y to it. Very annoyng.

So I thought what if we replace it with a single nginx. 



## Bare metal (TODO think if we should replae it with something else)

At the same time I remember that I read that some company (basecamp?) moved from cloud to bare metal and saved a lot of money.

I had some conserns about managing the database myself 

And actually I relized that I pay only XX/month for my dedicated server on Hetzner. TODO list specs.

It's quite a powerful machine - much better than the containers I used for hosting the apps. So I asked AI if all these services would fit a machne like that. It said yes, but room to spare.

My main concern with bare metla was running the database for that, but then I realized that if I do regular backups myself and periodically check that these backups work, it doesn't really matter if I host the database myself or pay somebody to manage it.

So I decided to explore the bare metal opiotn. 
The problem was that I rented this machine in January 2026 and pay X/month for that. You can't find prices like that anymore. I definitely didn't want to pay Y/mo (current price), so I wanted to find a cheaper alternative.

So I asked the agents to look for hosting alternatives. I created a Revolut card with limit of 100EUR per month and gave them a task - find two machines with 64 GB RAM each with budget of 70-80 eur. If it was 4 machines iwth 32 gb each it would also work for me. 

I went to bed and asked the agents to be ready by the next morning, China time.

In the end, they picked two Cloud VPS 16 instances from [Contabo](https://contabo.com/), each with 16 cores and 64 GB of RAM. The promo price was about €29.60 each, and the total came to €70.44 per month including VAT.

This price already incde the machines and IP addresses, so I didn't need to pay for anything extra like loadbalancers. 


## Colify 

I needed a way to manage the applications in the same way as Kubernetes or ECS do that: I have the docker images and have hte container manager take care of deploying and serving them.

I didn't want to use Kubernetes because it felt like an overkill for that I wanted, so I started searching for an alterinative. 

AI suggested a few options and I decided to go with [Coolify](https://coolify.io/). Coolify is an open-source, self-hosted platform for deploying apps. It runs Docker containers and puts a Traefik reverse proxy in front of them, which handles routing and TLS certificates - this is what ELBs were doing for me in AWS.


I asked the agents to install Coolify and connect two servers in a private network, so I didn't have to expose the database externally. While I was having breakfast in the morning, agents fiinshed the initial setup with each running in staging and a database container for each. ECR was replaced with GitHub Container Registry.

The apps were running but had no data. 

## The migration

The plan was to migrate the apps in order:

- First move Relay, I wasn't using  oftne back then
- Then move Ai shipping labs, which has less traffic 
- Anf hten finally move the counte management platform, which has more traffic than all the other apps

Foe ach app, the plan was to 

- Get the data our of RDS 
- Load it into the new database
- Make sure the app is healthy
- Update the CloudFront origin to point to the new server
- Stop the ECS instances a
- Keep the RDS instances for some time as a backup plan
- Create the final RDS snapshot
- Delete the RSD and the rest of the infra 

Relay didn't have a lot of data to migrate, so it was a good way to test that it worked. The rest went well too, so later that day we switched all DNS and CloudFront for the apps to Coolify's Traefik on Contabo. All three came up healthy. 

When everything was healthly, we removed:

- All the Application Load Balancers
- The public IPv4 addresses
- The a NAT gateway and the course-management bastion


## Observability 

For the course management platform I uawd cloudwatch for monitoring, but since the services were off AWS, I wwanted to replce it too and chagne it for a small monitoirng stack.

First the agents recommentd the usual grafana+prometeus+loki+... setup. That seemed like an overkill - each of these apps would be a separate container and I didn't see a point in that. 

So I asked AI to implement a simple one-contaer approach, and it used VictoriaMetrics, VictoriaLogs, and configured Vector to ship logs and metrics into them. I use vmui for day-to-day checks. I put all the setup into [alexeygrigorev/coolify-observability](https://github.com/alexeygrigorev/coolify-observability).

If there are problems, I get an alert to my email, but my agent also gets a copy. Then the agent wakes up and fixes it. It was especially useful on the first days when the apps were't working properly and it would immediately react to the problems and stabilize the setup. 

## Backups 

I learned the hard way that having data backups is important.

I have a regular backup job that takes the entire database dump and saves it to S3. Between the dumps, all the inserts are tracked too, so if I wanted to recover a database at a particular point of time, I'd take the backup, and then replay all the changes that happened since the snapshot. 

If a backup job doesn't get triggered or the number of rows in the export is too little, the monitoring system detects it and fires an alert.

I also learned that thinking that you have a backup is not enough, you also need to make sure that these backups can be used. 

So there's another job that I run weekly: we check how long it takes to restore a postres dump. On real data, it takes about 26 seconds.

If this job doesn't get triggered, the monitoring system detects that too and fires an alrt. 

## Problems 

It didn't go seamlessly and there were some problems. But because there was a feeback loop alert -> dev agent, most of these problems were solved before I even noticed them. 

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

But there was one noticeable problem where I had to intervene. One of them was that the websites were serving dummy data for some time. Luckily I noticed that, and asked to fix it. But the users noticed it too and I had a few emails asking about missing data. 

Another one was the deployument. It wasn't zero-downtime: initially when we deployed I'd get 503 alerts and the dev agent would brush them off (todo find the corret word ) saying it was a deplou. So I asked to have a proper zreo-downtime way like we had with ELB and ECS, and then it stopped happening. 

## The costs before and after

On October 21, the cost Explorer showed about $455.50.

This is the daily cost of the main AWS account around the cutover:

- October 2 to 21, everything on AWS: $17.25 per day on average, between $16.14 and $21.02
- October 22, the cutover day: $8.18
- October 23: $3.52
- October 24 to 31: between $2.36 and $3.74 per day
- November 2 to 26: between $2.58 and $5.40 per day, $3.78 on average

TODO turn it into a graph

Of course we need to add 70 eur on top of that for COntabo. 

Also, now I regularly send the newsletter via SES, which adds $13 on these days. 

On a regular November day, the main AWS account costs about $3.78. Together with Contabo, that's about $6.38 per day, compared with $17.25 per day before the move.


## My AWS bill

I'm writing this article on November 26, and the cost explorer shows $216.16. 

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


Business Support+ costs $29/month. I'm still thiking if I should keep it or not, but because AWS SES is critical for DataTalks.Club (we have our newsletter there!), I believe I should keep it in case I run into some problems with SES.

Also, I have to pay for RDS backups. I was very obsessed with creating backups - you'd be too if you dropepd a production database. So obsessed that I created literally undeletable RDS backups. Some of these backups have the 90-dya retenrion posilty and that costs aroud $1.27 per day. The latest ones are from October 22, so I'll have to pay for them until January 20 when they expire.

Route 53 also grew. Before it was little (how much?), but now much more.  DNS queries cost about $0.40 per day before and after the move. TODO explain what it is 

I'll keep using AWS for:

- SES for sending email, and the SQS queues that Relay uses for SES webhooks
- An S3 bucket for Coolify database backups
- Route 53 DNS and the CloudFront distribution in front of Relay


## 

Now on a regular day my bills went down from $17.25 to about $3.78 on AWS plus $2.60 for Contabo. That's X% reduction (Todo)

I also did most of this work from my phone by talking to my dev assitant. The assistant can connect to my Hetzner and create an agent sessoin there, and then watch it complete. It can also receive email, including alertsm, and quickly iterate. Setting the alerts from the ery begiinign and making the agent handle them was one of the moist imporatnt parts of makign this migration possible. 

And I had a lot of certainty in my backkups. I was very certain I can recover my data if things go wrong, so I was not afraid to let agents handle this completely when I didn't even have access to my conpute rand phone internet connection was great too. In the worst case, i'd re-route the traffic back to AWS and finish the migration when I'm bakc home in front of the computer. But I didn't need any of that and migration went smooth. Most of youd idn't even notice any changes. 

TODO finish?

