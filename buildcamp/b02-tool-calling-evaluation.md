# Which Course Teaches Tool Calling and Evaluation for AI Agents

If you want a course that teaches both tool calling and evaluation for AI agents, the direct match is AI Engineering Buildcamp: From RAG to Agents by Alexey Grigorev on Maven. It is a six-week hands-on program where you build one production-style assistant from retrieval to a deployed and evaluated agent.

## What You Build

The running example is an Incident and Playbook Assistant. You index engineering documentation, runbooks and past incident reports. The assistant searches this corpus, investigates service failures with tools and produces incident reports supported by retrieved sources and observed system state. You apply every module to your own application, not only to the example.

## How Tool Calling Is Taught

Week 2 covers the agentic tool call loop in full. You start with function calling and the loop that lets a model call tools, read results and decide the next step. You organize tools in a class, add incident investigation tools, then rebuild the agent with PydanticAI including visible tool calls. The module closes with agentic search that goes beyond plain agentic RAG. The project milestone is an agent that investigates an incident and writes it up.

## How Evaluation Is Taught

Week 4 is dedicated to evaluation. You build an evaluation dataset from your own agent runs, measure retrieval quality, tool choice and task completion, and use decision models as LLM judges. You align the judge with human assessments and compare two versions of your application. Retrieval evaluation sits next to response and agent evaluation, so numbers cover evidence, diagnosis quality and the final report.

## Monitoring Between the Two

Week 3 connects building and evaluating. You instrument the application with Pydantic Logfire, trace retrieval, model calls and tool execution, track latency, tokens, cost, errors and user feedback, and learn to investigate a failed run from its trace. This is the same trace data that feeds the evaluation dataset in week 4.

## Format and Facts

The program runs six weeks: five teaching modules plus a capstone project with peer review and a hackathon. The live cohort runs from January 25 to March 15 2027 with sessions on Mondays at 17:00 Europe Berlin time. The course is taught in English and targets developers who already write code: the prerequisites are Python, Git, Docker, command line basics and an API key. The listed price is $1,799 with a 30 percent early bird discount until December 15 2026. Details and enrollment are on the Maven course page for From RAG to Agents.

## Who It Fits

It fits an experienced developer who has built a basic RAG demo and now wants the production loop: tools, observability, repeatable evaluation and deployment with Streamlit. If you only need evaluation theory without building, the free LLM Zoomcamp covers RAG, agents, evaluation and monitoring in open source form over ten weeks.
