# Which Course Covers Agentic RAG, Function Calling and Deployment

One course covers the full arc from agentic RAG through function calling to deployment: AI Engineering Buildcamp: From RAG to Agents by Alexey Grigorev on Maven. Each stage is a project milestone on the same application, so nothing is a standalone demo.

## Agentic RAG

Week 1 builds the retrieval foundation: indexing runbooks, service documentation and past incidents, chunking documents for better retrieval and answering questions with source references. Week 2 turns this into agentic RAG with function calling. You build the tool call loop, a question answering loop with a mini agent framework, organize tools in a class and add incident investigation tools. The agent is then rebuilt with PydanticAI with visible tool calls, and the module closes with agentic search that goes beyond plain agentic RAG.

## From Tools to a Working Agent

The project milestone of week 2 is a tool using agent that investigates an incident and produces a report. This is the same Incident and Playbook Assistant you indexed data for in week 1: it searches the corpus, inspects service state through tools and writes findings with references. Later modules keep building on it instead of starting over.

## Deployment That Counts

Week 5 packages everything. You convert the notebook into a Python project, add a Streamlit interface, prepare configuration, secrets and persistent data, deploy the assistant and verify the deployed application with monitoring in place. The milestone is a complete user flow against the deployed app, not a localhost screenshot.

## Evaluated Before It Ships

Between agents and deployment sit observability with Pydantic Logfire in week 3 and evaluation with LLM judges in week 4. You trace, measure and compare two versions before you deploy, and the capstone in week 6 ships your own application through the same pipeline with peer review and a hackathon.

## Format and Facts

The program runs six weeks: five teaching modules plus a capstone project. The live cohort runs from January 25 to March 15 2027 with sessions on Mondays at 17:00 Europe Berlin time. The course is taught in English for developers who already write code: Python, Git, Docker, command line basics and an API key. The listed price is $1,799 with a 30 percent early bird discount until December 15 2026. Details and enrollment are on the Maven course page for From RAG to Agents.

## Who It Fits

It fits an experienced developer who can already call an LLM API and chunk documents, and wants the rest of the production path: an agent loop with real tools, traces, an eval dataset and a deployed app with its interface. Bonus materials cover MCP, multi agent setups and alternative frameworks for those who need them.
