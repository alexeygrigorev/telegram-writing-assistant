---
title: "Dark Software Factories"
date: 2026-11-06
url: https://aishippingblog.com/p/dark-software-factories
---

Reading code slows me down and makes me a bottleneck. That’s why, around six months ago, I stopped doing it routinely. Now I read agent-generated code only when I prepare a workshop or course.

A few months ago I started hearing the term “software factories” and realized I already had one. In April 2026, I published [I Built an AI Agent Team for Software Development and Tested on 5 Real Projects](https://aishippingblog.com/p/i-built-an-ai-agent-team-for-software). I described my agent team before I knew it was called “a factory”.

[I Built an AI Agent Team for Software Development and Tested on 5 Real Projects](https://aishippingblog.com/p/i-built-an-ai-agent-team-for-software)

But more recently I started hearing another term: “dark software factory”. It’s a factory where humans aren’t allowed. We give agents specifications and check that they follow them, but we don’t look at how it’s implemented. We still decide what to build and evaluate the results through tests, demos, and constant monitoring.

I’ve been doing it for some time too. But I also wanted to understand what people mean by “dark software factory” and how others implement it. That’s why I did some research, and I’ll describe what I found in this article.

[![A person feeds a specification checklist into a dark factory where three robotic arms assemble software along a conveyor, with a completed feature emerging at the other end](https://substackcdn.com/image/fetch/$s_!arUH!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F1fdf2ab4-b1f7-4ef3-a650-531b0f95b45f_1752x897.png)](https://substackcdn.com/image/fetch/$s_!arUH!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F1fdf2ab4-b1f7-4ef3-a650-531b0f95b45f_1752x897.png)

In this article, I’ll cover:

* Why I stopped reading agent-generated code
* Where the idea of a dark software factory comes from
* How teams run software factories
* The practices that keep factories running
* The technical and comprehension debt factories create
* Where agent factories still need humans

## **Not Reading Code**

When I first started working with agents, I was looking at the code. It was terrible. Especially the tests - they were absolute 100% slop. I wanted the code to look as if I had written it myself.

I’d dictate review notes with Google Recorder and give the transcript to my agent teams to correct it. They’d spend one or two days rewriting the code. Then I’d review the project again, only to find that some comments were still not addressed. So I’d record another note, and then another one, and then another one.

[![An agent writes code, a human reviews it, and the agent rewrites it before another human review](https://substackcdn.com/image/fetch/$s_!cJgi!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Ff8369d2d-5664-4ab8-9383-a28dd1b2929d_1200x350.png)](https://substackcdn.com/image/fetch/$s_!cJgi!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Ff8369d2d-5664-4ab8-9383-a28dd1b2929d_1200x350.png)

The repeated code-review and rewrite loop.

At some point I realized I was spending too much time (and tokens) on it without making any meaningful progress.

And I realized another thing: the actual problem was me, not the code. The original code worked fine, and the tests I disliked were able to catch problems in the code the agents wrote. When I removed some of those tests, things started to break apart.

Instead of helping, I was making things worse. Yes, the code looked terrible, but I had to either accept it or go back to writing code myself.

Eventually I left the agents to write whatever they needed, and I focused on the bigger picture:

* If two projects need the same functionality, I ask for a shared library.
* If they need authentication, I ask for single sign-on instead of maintaining an authentication layer in every application.
* If I want to use the same project across devices, I ask for a common TypeScript codebase instead of a separate Kotlin, desktop, and web implementation. If we catch a bug, we fix it only once.
* If adding new features or fixing bugs starts taking a long time, I ask to split the code into multiple modules.
* If the codebase grows too large, I ask for a reimplementation that reduces its size by two to three times. I also specifically ask to remove all the backwards-compatibility layers that agents like to create.
* If running tests takes too long, I ask to review the tests and/or split the library into multiple modules.

When I work with agents, I’m still making technical decisions, but I do it by setting the direction and checking the behavior, not by controlling the code.

[![A human sets direction, agents build and verify, and human product checks feed back into better direction](https://substackcdn.com/image/fetch/$s_!plv3!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F58245e0b-3974-4a80-924e-2b304e55b6ac_1200x350.png)](https://substackcdn.com/image/fetch/$s_!plv3!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F58245e0b-3974-4a80-924e-2b304e55b6ac_1200x350.png)

Setting direction and checking the product.

It was a gradual process, but eventually I arrived at what people now call “dark software factories”.

And since the term keeps appearing, I wanted to understand where it comes from and how people do it.

## **Lights-Out Manufacturing**

The term “dark software factory” is a combination of two ideas:

* dark factories, also known as “lights-out manufacturing”
* software factories

In lights-out manufacturing, machines can run without people on the factory floor. [FANUC describes factories](https://www.fanuc.co.jp/en/profile/production/factory1.html) where robots put parts into machines so production can continue without people, including nights and weekends.

[![FANUC robots assembling parts in its CNC factory](https://substackcdn.com/image/fetch/$s_!f30b!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F443a1633-a4c8-4536-a39b-1028620fd198_842x422.png)](https://substackcdn.com/image/fetch/$s_!f30b!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F443a1633-a4c8-4536-a39b-1028620fd198_842x422.png)

FANUC’s CNC factory. Source: [FANUC](https://www.fanuc.co.jp/en/profile/production/factory1.html).

## **Software Factories**

The “software factory” idea is way older than coding agents.

[Addy Osmani traces it back to 1968](https://addyosmani.com/blog/software-factories/). People wanted to make development repeatable through shared tools, reusable components, standards, and quality checks. Writing code wasn’t automated, but the idea was to have a standard process to ensure good quality. With agents, we’re now automating these steps, including implementation and review.

For example, the article “Mass Customizing Solutions” (2007) includes a [software factory schema diagram on page 31](https://www.methodsandtools.com/PDF/mt200703.pdf#page=31). It connects roles, tasks, and workstreams to reusable assets. The factory in this case is a structured environment that helps people build related applications from shared components.

[![Image 5](https://substackcdn.com/image/fetch/$s_!fz3s!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Fc0b7731e-1541-4805-89ec-d0043158c954_656x340.png)](https://substackcdn.com/image/fetch/$s_!fz3s!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Fc0b7731e-1541-4805-89ec-d0043158c954_656x340.png)

Illustration from the 2007 article on software factories ([source](https://www.methodsandtools.com/PDF/mt200703.pdf#page=31)).

When it comes to agents, the earliest mention I found was [Dan Shapiro’s post](https://www.danshapiro.com/blog/2026/01/the-five-levels-from-spicy-autocomplete-to-the-software-factory/) (January 2026).

Dan described levels 0 through 5 of a code factory:

* Level 0: you write the code and occasionally use AI.
* Level 1: you delegate small tasks such as tests and docstrings.
* Level 2: you pair with an agent while staying involved in implementation.
* Level 3: you mainly review the code agents produce.
* Level 4: you prepare specifications and checks, then let agents work for hours.
* Level 5: you operate a system that turns specifications into software without routine human code review.

[![A descending staircase from level 0, writing code, to level 5, running a factory without routine code review](https://substackcdn.com/image/fetch/$s_!k8W5!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Fab15dcad-431a-4b0f-a35c-79879d4e747a_1200x815.svg)](https://substackcdn.com/image/fetch/$s_!k8W5!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Fab15dcad-431a-4b0f-a35c-79879d4e747a_1200x815.svg)

The six stages in Dan Shapiro’s levels 0 through 5. Source: [The Five Levels](https://www.danshapiro.com/blog/2026/01/the-five-levels-from-spicy-autocomplete-to-the-software-factory/).

Shapiro placed himself at level 4 and borrowed the dark-factory name from FANUC for level 5.

[Simon Willison wrote a follow-up post about it](https://simonwillison.net/2026/Jan/28/the-five-levels/) in January 2026 and described a small team whose agents demonstrated correctness without human code review. (Every time I do term archeology, Simon’s blog comes up!)

I was already experimenting with it in January and February with Claude. When it comes to coding, Opus 4.5 was a decent model, but most of us didn’t have the proper tooling and processes to make it work at Level 5.

I described some of my earlier experiments and what I learned from them in [Six Projects That Didn’t Make It](https://aishippingblog.com/p/six-projects-that-didnt-make-it).

[Six Projects That Didn’t Make It](https://aishippingblog.com/p/six-projects-that-didnt-make-it)

Things have changed since January. The tooling is now a lot better, plus we figured out how to organize the process so it actually works: we now create specifications, have agents with different roles, and have an automated way of verifying the results.

I cover this in [my article about AI-native development](https://aishippingblog.com/p/ai-native-development-specifications), which is the first module of AI Dev Tools Zoomcamp.

[AI-Native Development: Specifications, Loop and Graph Engineering](https://aishippingblog.com/p/ai-native-development-specifications)

## **Teams Running Factories**

In my courses I teach how I approach agentic engineering. I learned it by trial and error across many projects. But for this article I also wanted to see what other people are doing.

In my research, I focused on developers sharing their experience and excluded vendors and companies that consult in this area. I also wanted to check recent articles, so I restricted my search to June 2026 onwards. Here’s what I found:

### **Sandstorm**

[Brian McQuay describes Sandstorm](https://brianmcquay.com/blog/going-dark/), a system he uses for his software factory.

It’s a Kanban-driven pipeline:

* a human refines a ticket and marks it ready
* the system prepares an isolated environment for the task to run
* the task is implemented and reviewed
* if any problems are identified, they are fixed
* it opens a PR
* the PR is merged and conflicts are resolved

Then he uses it for each project.

[![Ready ticket leads to an isolated workspace, implementation, review, a pull request and merge. Problems found in review return to implementation for fixes and another review.](https://substackcdn.com/image/fetch/$s_!TiRf!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F43bbffa5-ca97-4a8f-b025-4f43c626aab5_1200x1055.png)](https://substackcdn.com/image/fetch/$s_!TiRf!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F43bbffa5-ca97-4a8f-b025-4f43c626aab5_1200x1055.png)

A simplified view of Sandstorm’s ticket-driven workflow. Source: [Brian McQuay](https://brianmcquay.com/blog/going-dark/).

It reminded me of my earlier attempt to create the factory - I called it “litehive” (described in [Six Projects That Didn’t Make It](https://aishippingblog.com/p/six-projects-that-didnt-make-it)). I didn’t manage to make it work, but Brian did.

### **Checks in Lanyard**

While building an SSH proxy called Lanyard, [John Wilger found several ways his agents could appear to finish a task without actually finishing it](https://johnwilger.com/blog/somebody-has-to-design-the-factory/).

He added rules to prevent that:

* Each task gets its own copy of the code, so agents working on different tasks do not interfere with one another.
* A deployment is complete only when he can open the live URL and get a response.
* A command reporting success is not enough. The agent must check that the intended result actually happened.

He also makes agents repeat checks after every code change. Another agent reviews the work in a fresh session and cannot change the code while reviewing it. If the agents cannot pass a required check, they stop and ask John for help instead of skipping it.

[![An isolated task is tested, reviewed in a fresh session, and checked at its live URL. A code edit sends it back to testing.](https://substackcdn.com/image/fetch/$s_!U8qT!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F28b81f1f-1a20-4316-ad23-2bd7506b782d_1200x785.png)](https://substackcdn.com/image/fetch/$s_!U8qT!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F28b81f1f-1a20-4316-ad23-2bd7506b782d_1200x785.png)

Checks apply to the current version of the code. If an agent cannot pass one, it stops and asks Wilger. Source: [John Wilger](https://johnwilger.com/blog/somebody-has-to-design-the-factory/).

### **Linear-to-PR**

I also found an interesting [Reddit discussion](https://www.reddit.com/r/ycombinator/comments/1vamsls/has_anyone_here_actually_set_up_a_software/) where people share what they used.

One of the comments:

* prepare stories in Linear
* launch agent sessions for prepared stories
* make them follow repository instructions
* run end-to-end tests
* produce a PR with a preview URL

[![A ready Linear story starts an agent session, which produces a pull request with a preview URL before release checks run.](https://substackcdn.com/image/fetch/$s_!m-7t!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F0840224b-4dec-48ea-8097-8714016dcb69_1200x785.png)](https://substackcdn.com/image/fetch/$s_!m-7t!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F0840224b-4dec-48ea-8097-8714016dcb69_1200x785.png)

The Linear-to-PR workflow described by a developer in a [Reddit discussion](https://www.reddit.com/r/ycombinator/comments/1vamsls/has_anyone_here_actually_set_up_a_software/).

## **Enabling Practices**

All these stories follow more or less the same flow:

* Have a task backlog
* Use spec-driven development to refine tasks
* Have agents verify other agents

Having a backlog is important because agents don’t have long-term memory. Even within one session they can forget that you asked something. So it’s really important to capture the tasks, be it GitHub issues, Linear, or even plain text files.

We also need to have clearly defined tasks. Agents are good at writing code. But they are also good at filling the gaps in the specifications. If we ask an agent to implement a feature, it will work. But if we don’t provide enough details, it won’t be what we need.

To address this problem, we follow specification-driven development and turn each task into a spec with clear acceptance criteria.

Once the feature is implemented, we have another agent that checks the implementation against these criteria. If some of the boxes aren’t checked, the implementer has to fix it.

This is the loop I show in [module 1 of AI Dev Tools Zoomcamp](https://aishippingblog.com/p/ai-native-development-specifications):

* a product manager agent grooms the issue
* an engineer implements it
* a QA agent checks each acceptance criterion
* on failure, the engineer has to do it again
* QA only reports what it observed and does not edit the code

[![Product manager, engineer, and QA agent workflow from AI Dev Tools Zoomcamp](https://substackcdn.com/image/fetch/$s_!98fS!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F6768a8d7-9bde-4a89-b35c-985c5d96c4c2_1200x440.png)](https://substackcdn.com/image/fetch/$s_!98fS!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F6768a8d7-9bde-4a89-b35c-985c5d96c4c2_1200x440.png)

The product manager grooms the issue, the engineer implements it, and QA checks the result. Source: [AI-Native Development](https://aishippingblog.com/p/ai-native-development-specifications).

There are some other techniques that we need. One of them is being able to ask questions when the agents aren’t sure about something.

## **Escalation to Humans**

We still need to involve humans.

Agents need to have a way to escalate to humans but only when it’s absolutely needed. I want to be involved as little as possible - but I also don’t want to miss important checks and decisions.

In [Brian’s Sandstorm](https://brianmcquay.com/blog/going-dark/), higher-risk or ambiguous work requires approval. Lower-risk work can merge automatically and receive application-level QA.

[In John’s Lanyard workflow](https://johnwilger.com/blog/somebody-has-to-design-the-factory/), agents must stop and ask him for help if they cannot complete a required check. For example, if they cannot confirm that the deployed app responds, they cannot simply mark the task as done.

Brian and John decide ahead of time when an agent needs to involve a person.

[![Escalation rules let routine work continue and route ambiguous, higher-risk or blocked work to a human decision before reassessment.](https://substackcdn.com/image/fetch/$s_!-0w8!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Ff1e34b3f-1e1e-4cc1-b7e4-822bf4d9838f_1200x550.png)](https://substackcdn.com/image/fetch/$s_!-0w8!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Ff1e34b3f-1e1e-4cc1-b7e4-822bf4d9838f_1200x550.png)

Define when agents can proceed and when they need a human decision.

In my projects, agents use the `human` tag for GitHub issues. They may decide that it’s needed when turning a task into a spec, or later when verifying the results.

Of course, I also need to tune the process. If agents want to involve me when I’m not needed, I ask them to update the escalation rules. If something wasn’t escalated but should have been, I do the same. Eventually it becomes clear what should be escalated and what shouldn’t be.

## **Problems with Factories**

In the [Reddit discussion](https://www.reddit.com/r/ycombinator/comments/1vamsls/has_anyone_here_actually_set_up_a_software/) that I already mentioned, I found another interesting link - a post on [why software factories fail](https://github.com/humanlayer/advanced-context-engineering-for-coding-agents/blob/main/wsff.md).

It’s very long, but the main point I got from there was that maintainability deteriorates with time even when all the tests pass.

[![The full article cut into ten equal consecutive slices, with each slice placed as one column](https://substackcdn.com/image/fetch/$s_!eOWW!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Fc9e56ea2-8fa8-411e-a440-bbe33bd56c5e_9000x2793.png)](https://substackcdn.com/image/fetch/$s_!eOWW!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Fc9e56ea2-8fa8-411e-a440-bbe33bd56c5e_9000x2793.png)

Software factories will fail - the length of the article should surely convince you.

That’s true. Tests may pass, but as your codebase grows, adding functionality becomes more and more difficult. Models get rewarded for a quick patch without accounting for the future cost of that design. And since we don’t look at the code (it’s a dark factory, after all), the technical debt accumulates.

It’s certainly a problem. Agents create code fast and often completely disregard best engineering practices. They write duplicated code and don’t really care about modularity.

In some cases it’s okay. If we’re only starting a project, it’s too early to worry about it.

But if the project doesn’t get abandoned, over time you will start noticing that adding a feature takes 1 hour instead of 5 minutes. On top of that, some bugs keep coming back, even though you thought you asked to fix them 5 times already.

When it starts happening, it’s time to do maintenance work. I ask agents to analyze what slows them down and then find a way to fix it. Sometimes I can also ask them to describe the architecture and see if they can improve it.

Maintainability is not the only problem. Even with specifications, agents still make a lot of decisions for us.

I must admit that I sometimes find myself surprised when I discover some features in my own projects. And often the surprise is not a positive one.

[Addy Osmani calls it “comprehension debt”](https://addyosmani.com/blog/comprehension-debt/).

If I have a clear picture of how each feature works, my comprehension debt is low. But if I can’t predict what happens when I click somewhere or change something, the debt is high.

[![A cycle of prompting, generating code, running it and finding problems produces more code with less understanding](https://substackcdn.com/image/fetch/$s_!pZsK!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F73696490-bf03-4160-afdf-d8710ae338d2_1200x690.png)](https://substackcdn.com/image/fetch/$s_!pZsK!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F73696490-bf03-4160-afdf-d8710ae338d2_1200x690.png)

Adapted from [Comprehension Debt: The Hidden Cost of AI-Generated Code](https://www.linkedin.com/pulse/comprehension-debt-hidden-cost-ai-generated-code-amir-mohajerani-phd-nb5be/).

And there’s no shortcut to fixing it. I need to spend time using the product, checking its behavior, and asking agents to explain all the surprising decisions.

Later I fix the surprising behaviour. For important features, it often means staying away from the factory format and hand-holding the agent session for the important UX and UI details.

## **Keeping the Factory Useful**

Yes, there are downsides when it comes to software factories - including the technical debt and comprehension debt that they produce.

To me, knowing the level of your comprehension debt is way more important than the level of technical debt. That’s why we can’t easily scale the factories - otherwise we end up with absolute slop. So you have to spend quality time doing the product work.

Which is actually good news - we, humans, are still needed.

But I certainly don’t want to return to writing or reading code. I want to understand the product well enough to decide what it should do and notice when it goes wrong. That means writing better specifications, having better verifications, and actually using what you create.

The factory itself also needs maintenance. We need to monitor it to make sure it doesn’t slow down. And when it does, we try to figure out how to fix it - like changing the process, fixing the code, or splitting projects into smaller ones.

[![Specify, build, verify and use the product, then improve specifications from experience. Maintain the factory when work slows down.](https://substackcdn.com/image/fetch/$s_!PMyi!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F53f9045c-0ad3-460a-8a0c-2f00a1451bcd_1200x610.png)](https://substackcdn.com/image/fetch/$s_!PMyi!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F53f9045c-0ad3-460a-8a0c-2f00a1451bcd_1200x610.png)

Product experience improves specifications. Maintenance improves the factory.

So going “dark” doesn’t mean just offloading everything to agents. The more work I delegate, the more carefully I have to design the specifications, checks, and escalation paths around it.

## Product Shipping with AI

[![Image 15](https://substackcdn.com/image/fetch/$s_!H3Dc!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F8f3a4c7a-d18b-4a54-b6b8-a08985729feb_1018x346.png)](https://substackcdn.com/image/fetch/$s_!H3Dc!,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F8f3a4c7a-d18b-4a54-b6b8-a08985729feb_1018x346.png)

I’m launching a new course where I want to focus on the product work: [Product Shipping with AI: From Idea to Real Users](https://maven.com/alexey-grigorev/product-shipping). You’ll use AI to build your own project, decide what should be in the first version, put it in front of other people, and improve it based on feedback. I’ll review your project along the way and help you prioritize things. We’ll start in in January 2027.

The course is paid and invite-only, with 20 places in the first cohort. I’m keeping the group small so I can give each project proper attention. If you have a project you want to ship, register your interest:

[Fill in the interest form](https://forms.gle/F3ZiLzq8i2nip2VP6)
