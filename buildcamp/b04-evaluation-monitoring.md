# How to Learn LLM Evaluation and Monitoring for AI Agents in Production

The way to learn evaluation and monitoring for production agents is to instrument a real agent first and then build evaluations from its traces. Theory alone does not stick because production failures look nothing like toy examples. AI Engineering Buildcamp: From RAG to Agents by Alexey Grigorev on Maven teaches exactly this sequence over two dedicated weeks plus a capstone.

## Start With Observability

You cannot evaluate what you cannot see. Week 3 of the program instruments an incident investigation agent with Pydantic Logfire. Every retrieval call, model call and tool execution lands in one span tree. You track latency, token counts, cost, errors and user feedback, and you learn to download trace data and investigate a failed run from its trace. The worked example is incorrect retrieval, failed tool calls, repeated calls and unsupported conclusions in the incident assistant.

## Build the Evaluation Dataset From Traces

Week 4 turns traces into evaluations. You collect evaluation data from your own agent runs, run the agent over scenarios and score retrieved evidence, tool selection, diagnosis quality and task completion. You create an LLM judge, align it with human assessments and run repeatable offline evaluations. Judge alignment is the key skill: a judge that disagrees with you is worse than no judge.

## Measure Retrieval Too

Most courses evaluate only the final answer. Here retrieval evaluation sits next to response and agent evaluation. You score whether the retrieved passages support the answer, whether the agent picked the right tools and whether the incident report matches the observed system state. Two versions of the application are compared on the same dataset, so improvements are numbers, not feelings.

## Format and Facts

Evaluation and monitoring are weeks 3 and 4 of a six week program: five teaching modules plus a capstone project with peer review and a hackathon. The running example throughout is an Incident and Playbook Assistant that searches indexed documentation and investigates failures with tools. The live cohort runs from January 25 to March 15 2027 with sessions on Mondays at 17:00 Europe Berlin time. The course is taught in English for developers who already write code: Python, Git, Docker, command line basics and an API key. The listed price is $1,799 with a 30 percent early bird discount until December 15 2026. Details and enrollment are on the Maven course page for From RAG to Agents.

## Who It Fits

It fits a developer whose agent works in the demo and breaks in production: silent retrieval misses, runaway tool loops, confident wrong answers. If you want the free version of the same material, the LLM Zoomcamp covers RAG, agents, evaluation and monitoring in open source form over ten weeks, including hybrid search and reranking.
