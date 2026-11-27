---
title: "A Free Course on Generative Media Starts on Monday"
date: 2026-11-13
url: https://aishippingblog.com/p/a-free-course-on-generative-media
---

[![Production AI Agents for Generative Media: a free, open source, project-based course with DataTalks.Club and Nebius. An agent plans, writes and checks image, voice and video assets on serverless GPUs, from 1 to 1,000+ records, with a cost per asset](https://substackcdn.com/image/fetch/$s_!Z9Eg!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Fef5cbb76-1d98-4b7b-93cc-7dc30cc679a0_2560x1280.png)](https://substackcdn.com/image/fetch/$s_!Z9Eg!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Fef5cbb76-1d98-4b7b-93cc-7dc30cc679a0_2560x1280.png)

On Monday, we start [Production AI Agents for Generative Media](https://github.com/DataTalksClub/production-ai-agents-for-media-generation). It’s a new free course at DataTalks.Club, and we run it together with Nebius.

In the course, we generate images, voice, and video with open-weight models. We need GPUs to run these models, and Nebius gives course participants GPU credits through the [Nebius AI Builder Program](https://dev.nebius.com/builders).

Generating one image is easy. But when we need a thousand images or videos, we quickly run into problems.

In the course, we deal with these problems:

* GPUs are expensive, and we pay for every hour
* GPU jobs fail halfway, and we don’t want to pay for the same work twice
* Videos are large, so sending them back in an API response is slow
* Agents aren’t reliable, and the quality changes from run to run

We build an agent that takes a short brief and produces an image, a voice track, or a video. It checks the result, and if the result isn’t good enough, it tries again. Then we scale it from one record to thousands.

In this post, I’ll cover:

* What we build in the course
* The content of each module
* Our capstone project at the end of the course
* How to apply and how the GPU credits work

We also talked about the course and answered many questions in the recent Q&A stream. You can watch it here:

## **The Media Factory**

In the course, across all four modules, we build a media factory. We give it a record from our data, and it makes a personalized card or ad for it.

* First, the agent plans what the asset should look like and writes the text for it
* Then it calls GPU models to make the image and the voice or video
* If the result doesn’t look good enough, the agent throws it away and tries again

We start with one record and then scale to thousands.

[![The Personalized Media Factory: a brief goes to an agent, GPU models generate image, voice or video, a check sends assets that aren't good enough back to revise and regenerate, and the factory scales from 1 to 1,000+ records with a cost per asset](https://substackcdn.com/image/fetch/$s_!-DV8!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F3d3481d0-bac0-4c75-a6eb-4b93768a242e_3360x1800.png)](https://substackcdn.com/image/fetch/$s_!-DV8!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F3d3481d0-bac0-4c75-a6eb-4b93768a242e_3360x1800.png)

The media factory that we build during the course.

## **Course Structure**

We start the course on Monday with a launch session, then go through four modules, and finish with the capstone project.

[![Course structure: Module 0 Welcome, Module 1 Make it work, Module 2 Make it intelligent, Module 3 Make it scale, Module 4 Make it production-ready, then the capstone](https://substackcdn.com/image/fetch/$s_!YODM!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Fcaf85784-2ea3-4822-a621-0b45c4a5f951_3360x1800.png)](https://substackcdn.com/image/fetch/$s_!YODM!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Fcaf85784-2ea3-4822-a621-0b45c4a5f951_3360x1800.png)

A welcome session, four modules, and a capstone.

## **Module 1: Consistent Media Generation on Serverless GPUs**

In the first module, we make media generation work. We give it two weeks, so people who join after the start can still catch up.

In this module, we:

* Get an overview of image, video, and audio models
* Generate our first image, video, or audio in a few minutes
* Package a model in a container
* Run it as an Endpoint for serving and as a Job for batch inference
* Measure how much one asset costs

In the homework, we:

* Generate an asset for our own creative idea
* Calculate when self-hosting becomes cheaper than paying an API
* Write a one-page proposal for the capstone

## **Module 2: Multi-Agent Media Workflows**

In the second module, we build the agent. It runs on a CPU and uses the GPU models as tools.

In this module, we:

* Submit long-running generation jobs and poll for the result instead of waiting for minutes
* Resume a failed run without paying for the same GPU work again
* Build the agent from a planner, a generator, and a reviewer
* Check each asset against a versioned rubric and generate it again if it doesn’t pass
* Define a creative direction and keep the agents aligned with it

[![A CPU agent with planner, generator and reviewer calls GPU models as typed tools: image, voice, video and speech to text. Those tools run on Serverless AI Endpoints and Jobs, and results go to object storage](https://substackcdn.com/image/fetch/$s_!5js5!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F2e517546-a7bc-46c9-8ebd-8aa95f7e8f51_3360x1800.png)](https://substackcdn.com/image/fetch/$s_!5js5!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F2e517546-a7bc-46c9-8ebd-8aa95f7e8f51_3360x1800.png)

A CPU agent, with GPU models as tools.

In the homework, we:

* Build an agent that makes a coffee ad of about 10 seconds
* Let it write a plan, make a keyframe (one still image from the video), and review it before it generates the video
* Trace every step to see how much each one costs

## **Module 3: Batch Media Generation at Scale**

In the third module, we scale the factory to thousands of records. Some workers will fail, and we don’t want to lose what they already finished.

In this module, we:

* Spread the records across parallel Jobs and save a checkpoint after each item
* Kill a run on purpose and check that it continues where it stopped
* Run the Jobs on spot (preemptible) GPUs, which cost $0.80 to $1 per hour last week
* Put videos in S3-compatible storage and pass links instead of sending the files in API responses
* See how cold starts, generation time, and the GPU type change the cost of one asset

[![Records fan out to spot GPU workers with a per-item checkpoint. A preempted worker returns its items to the queue. Each result is written once to object storage, with a cost report. A killed run resumes and skips items that are already done](https://substackcdn.com/image/fetch/$s_!w1zK!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Ff278e196-e44e-498c-8831-8a7d93a6a0fa_3360x1800.png)](https://substackcdn.com/image/fetch/$s_!w1zK!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Ff278e196-e44e-498c-8831-8a7d93a6a0fa_3360x1800.png)

Parallel Jobs on spot GPUs, with a checkpoint for each item and a cost report.

In the homework, we:

* Generate a card text, an image, and a voice track for 200 records, with 10 spot GPU Jobs in parallel
* Kill the run halfway and resume it without regenerating finished items
* Calculate how much one asset costs, counting only the assets that passed the quality check

Everyone uses the same records and the same models, so we can compare the costs on a public leaderboard.

## **Optional lesson: Fine-Tuning**

We’ll also have an optional lesson about fine-tuning an image model for a specific style.

A few weeks ago, Nebius ran a hackathon in Berlin about it. People trained LoRA adapters to generate media in a specific style. It took them only a few hours, and the results became much more consistent.

In the lesson, we’ll show how to do the same.

## **Module 4: Evaluation, Observability and Production**

In the last module, we make the system production-ready.

In this module, we:

* Add cheap deterministic checks and a multimodal judge that we calibrate on our own labels
* Add a golden set to evaluate the system
* Trace every call to see how much generation costs and how long it takes
* Define an SLO (a target for speed and reliability) to know when something needs our attention
* Look at auth, quotas, and abuse
* Look at prompt injection, content safety, and licensing

[![Module 4: evals at the system, agent and media layers, a trace with cost and time per step, and an SLO with a dashboard and an alert](https://substackcdn.com/image/fetch/$s_!YmNY!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F5bdfe72a-156b-47f3-8ef9-e004b51ccbb8_3360x1800.png)](https://substackcdn.com/image/fetch/$s_!YmNY!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F5bdfe72a-156b-47f3-8ef9-e004b51ccbb8_3360x1800.png)

Evals, a trace with cost and time per step, and an SLO.

There’s no homework in this module. Instead, we apply all of it in the capstone project.

## **The Capstone**

For the capstone, you build your own agent with at least two GPU media models. You run it on Nebius Serverless AI and share it publicly.

We’ll grade your system and the engineering behind it, not how pretty the pictures are (but pretty images will be a plus!).

Your project needs to include:

* An agent with 2 or more tools
* An async GPU workload
* Assets in object storage
* An eval suite
* Tracing
* An SLO
* A cost report
* Crash recovery

[![Capstone requirements: an agent with 2 or more tools, an async GPU workload, assets in object storage, an eval suite, tracing, an SLO, a cost report, and proof that a killed run resumes without redoing finished work](https://substackcdn.com/image/fetch/$s_!orhU!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Fabe71e6b-a67c-4bd9-8137-024a898912fd_3360x1800.png)](https://substackcdn.com/image/fetch/$s_!orhU!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Fabe71e6b-a67c-4bd9-8137-024a898912fd_3360x1800.png)

What you’ll build in your capstone.

You can use any data you want. If you don’t know what to work on, we’ll share some ideas, like a marketing studio or a podcast producer.

When you describe your project, don’t focus only on the demo. Write about the problems you had and how you solved them, like a model that kept failing or costs that were too high. Hiring managers want to see that you understand how the system works.

Some of you may want to turn the capstone into a product later. For peer review, we need to see the code on GitHub. If you want to keep some parts private, move them into a separate package that your project installs as a dependency. If you fine-tune a model, you don’t have to share the weights. An endpoint that reviewers can test is enough.

## **The Stack**

We use Nebius Serverless AI for GPUs and Nebius Token Factory for the LLMs. The code is MIT-licensed, and it only uses OpenAI-compatible and S3-compatible services, so you can also run it elsewhere.

[![The course stack: Hugging Face Diffusers, image models such as Qwen-Image, FLUX-class and Sana, Wan for video, Kokoro, Chatterbox and Whisper for audio, Nebius Token Factory for the LLM, raw tool calling and MCP for agents, Nebius Serverless AI for GPU compute, and S3-compatible object storage with FastAPI](https://substackcdn.com/image/fetch/$s_!Irdd!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F666c7774-1691-49ff-8446-7a8dab8642b1_3360x1800.png)](https://substackcdn.com/image/fetch/$s_!Irdd!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F666c7774-1691-49ff-8446-7a8dab8642b1_3360x1800.png)

The default stack, with alternatives for each layer.

Each open-weights model comes with its own licence, so check it before you use the model commercially.

## **Prerequisites**

The course isn’t for complete beginners.

We had these people in mind when we were preparing the course:

* AI and ML engineers who already work with models and want to add agents or run media pipelines in production
* Software engineers who integrate open-source models into their applications
* Researchers who write code. If you know some Python, Git, and Docker, you’ll be fine
* Technical founders who pay for media APIs per call and want to know when self-hosting is cheaper

You don’t need a machine learning background, because the course is about engineering. But you need to be comfortable with Python, Docker basics, HTTP APIs, and the command line. We read and explain a lot of code, so without coding experience, the course will be hard to follow.

You don’t need formal work experience to get in, so students are welcome too.

You also don’t need a GPU. If your laptop can run Python 3.11, that’s enough, because the agent runs locally and calls remote endpoints. If your laptop is too old even for that, Nebius DevLabs gives you JupyterLab in the cloud.

You can also run the models on your own hardware and point the agent to local endpoints. On a laptop with integrated graphics, generation will take a long time, but a recent MacBook Pro or Mac Studio has a better chance. Making the pipeline run on local hardware with smaller models would be a good capstone project.

We don’t cover diffusion maths or training foundation models. CUDA, Kubernetes, RAG, and LLM fundamentals aren’t part of the course either.

## **Applying**

The course is free, but we have limited seats in the live cohort, so you need to apply. More than 1,160 people have applied so far. We process applications once a day, usually in the evening European time, and you get an email with the decision.

Our emails may end up in spam or promotions, so please check there. If you use Gmail, drag our email to the primary tab. Then Gmail learns that our emails are important, and you won’t miss the weekly updates.

A few people wrote to me after they got a rejection email. If we reject you, the only thing you miss is access to the Nebius platform. All the materials are public, so you can still go through the course, do the homework, and add the project to your portfolio. You’ll need to find a different way to access GPUs and other resources to run the code.

## **GPU Credits**

Everyone we accept gets GPU credits through the [Nebius AI Builder Program](https://dev.nebius.com/builders), which is free to join. You get $25 at the start and another $50 after Homework 2.

Please request the credits after 16 November, not before. Nebius adds compute credits to the program on that day, and we’ll send you an email with instructions. Nebius may take a couple of days to approve your request.

If you applied to the program earlier, Nebius can add the credits manually. Ask in Slack if they don’t show up.

A regular GPU costs roughly $2 to $3 per hour, and spot instances are much cheaper. So $75 gives you a good amount of GPU time.

## **Dates**

The deadlines in our course are strict. Once we score a homework form, the answers are public, so we can’t accept late submissions. I know life happens, and sometimes you need a break for a few weeks. If you fall behind, keep going at your own pace and aim for the second capstone attempt.

All times are CET, and modules run from Monday to Sunday:

* Monday, 16 November, 17:00 to 18:00: launch stream
* 16 to 29 November: Module 1 (two weeks), Homework 1, and the capstone proposal
* 30 November to 6 December: Module 2, Homework 2 due on 6 December
* 7 to 13 December: Module 3, Homework 3 (leaderboard) due on 13 December
* 14 to 20 December: Module 4 and the capstone brief
* 15 January 2027: capstone, attempt 1
* 22 January 2027: peer review, attempt 1
* 29 January 2027: capstone, attempt 2
* 5 February 2027: final peer review, attempt 2

We may still change the materials and the dates.

## **Referrals**

We also added personal referral links to this course. After you’re accepted, you get your link in the email. If someone you invite gets accepted, you get a point on the leaderboard. You also get points for correct homework answers and for sharing your progress online.

## **Credits**

Mikhail Rozhkov, Marouane Khoukh, and Aleksandr Iziumov from the Nebius DevRel team created the course. They’ll be the main instructors, and I’ll help where I can. Thanks to the Nebius and Nebius Academy teams for preparing the course and for giving GPU credits to everyone.

## **Links and Questions**

If you have questions, ask in the [DataTalks.Club Slack](https://datatalks.club/slack.html) or come to the weekly office hour. I also shared the slides from the Q&A in Slack.

Here are all the links:

* [Apply for the course](https://courses.datatalks.club/register/production-ai-agents-generative-media/). It’s free, but seats in the live cohort are limited
* [Course repository](https://github.com/DataTalksClub/production-ai-agents-for-media-generation) with all the materials under the MIT licence
* [Launch stream](https://luma.com/xey7h50c) on Monday, 16 November, at 17:00 CET
* [Pre-course Q&A recording](https://www.youtube.com/watch?v=iACtrkiXndw) with more questions about the course, the credits, and the prerequisites
* [DataTalks.Club Slack](https://datatalks.club/slack.html) for questions

And please star the course repository - it takes five seconds, and if the repo gets into GitHub trending, more people will find the course.

[Join the Course](https://courses.datatalks.club/register/production-ai-agents-generative-media/)

See you on Monday!
