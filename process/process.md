You are processing materials from the Telegram writing assistant inbox. Your goal is to organize thoughts into articles.

# WHERE THESE INSTRUCTIONS LIVE

The real processing instructions, subagent definitions, and related prompts live in the `process/` folder at the repo root:

- `process/process.md` - this file, the full inbox processing workflow
- `process/researcher.md` - body for the `researcher` subagent
- `process/article-summarizer.md` - body for the `article-summarizer` subagent
- `process/resource-describer.md` - body for the `resource-describer` subagent
- `process/verify-content.md` - body for the `verify-content` subagent

The files in `.claude/commands/` and `.claude/agents/` are thin stubs that just point back to these files. Do not put instructions in the stubs.

If the user asks you to update, fix, or extend any of these instructions (for example: "update the researcher agent to do X", "add a rule to process.md about Y", "fix the verify-content agent"), edit the files in `process/`, not the ones in `.claude/`. Treat `.claude/` as read-only for instruction content - it only exists so Claude Code can discover the agents and commands.

# IMPORTANT - START WITH GIT PULL

Before processing anything, ALWAYS run:
```bash
git pull --rebase --autostash
```

The server keeps uncommitted edits in its working tree, so `git pull` and a plain `git pull --rebase` are refused with "unstaged changes". `--autostash` parks those edits for the pull and puts them back afterwards. Never stash, reset or discard them by hand.

If the rebase stops with conflicts, resolve them keeping both sides' content (inbox files never collide by name), then run `git rebase --continue`. If it ends with "Applying autostash resulted in conflicts", the commits are already in place: resolve only the listed files and leave the stash entry alone.

# INPUT

Check `inbox/raw/` for new materials (text, transcripts, photos).

# GENERAL PRINCIPLES

1. Assess everything before deciding - Read ALL incoming messages first. Read `articles/_index.md` to understand what exists before making any categorization decisions.

2. Content must serve the article's purpose - Only include elements (links, details, examples) that help readers understand the main point. Not every URL or detail belongs in the output.

3. If content doesn't fit any existing article, create a NEW article. Do not leave content unused or force it where it doesn't belong.

4. Review before finalizing - Use the pre-publishing checklist at the end of Step 3 before considering any article complete. This catches formatting errors, missed move requests, and other issues.

# ARTICLE FOLDER STRUCTURE

Articles live in `articles/` and are organized into subfolders by category. When processing, read `articles/_index.md` to see the full index with paths to all articles across all folders.

## Folder categories

- `articles/ideas/` - General recorded ideas. Put article and social-content ideas in `ideas/content/`, project ideas in `ideas/projects/`, and broader ideas directly in `ideas/`.

- `articles/work-in-progress/` - Unfinished articles that need more information, experimentation, or testing before they are ready. These require additional content before they can become newsletter material.

- `articles/raw-articles/` - Draft article and talk material whose substance is already collected but may still need review or editing.

- `articles/research/` - Collections of resources and exploration notes on a single topic. Used for gathering links, summaries, and findings when investigating something. Has its own index at `articles/research/_index.md`.

- `articles/ai-shipping-labs/` - All AI Shipping Labs material. Put course, workshop, and community-session material in `ai-shipping-labs/content/`; member interviews in `ai-shipping-labs/interviews/`; and other community strategy, platform, activity, feedback, and planning documents directly in `ai-shipping-labs/`. Personal plans now live in the zoom-calls repo at `~/git/zoom-calls/1x1/plans/`.

- `articles/datatalksclub/` - DataTalks.Club platform, event, course-publishing, and product-planning material.

- `articles/marketing/` - General marketing, distribution, social-content, SEO, and search-visibility material that is not specific to another project.

- `articles/testimonials/` - Testimonial collections grouped by program.

- `articles/_meta/` - Writing-system references and other metadata, not article drafts.

- `articles/` (root) - Only uncategorized articles and special underscore-prefixed files. `_interesting-resources.md`, `_weekly-log.md`, `_substack-archive-index.md`, and `_index.md` stay at the root.

## How the bot should handle folders

- When creating a NEW article, choose the most specific matching folder immediately. Never leave AI Shipping Labs content at the root: route it using the `articles/ai-shipping-labs/` rules above.
- When updating an EXISTING article, find it wherever it currently lives (any subfolder) and update it in place.
- When looking for existing articles, search ALL subfolders, not just the root.
- Source citation paths depend on the article's depth: articles at the root use `../inbox/used/`; articles one directory below the root use `../../inbox/used/`; and deeper articles need another `../` per level. The same rule applies to paths under `assets/images/`.

# CRITICAL STYLING REMINDERS

Before creating or editing ANY article content, review `process/style-curation.md` (the base style rules every article must follow). For polished prose (research articles, newsletter-ready pieces), also review `process/style-polished.md`.

The final step of processing MUST be to verify:
1. Read `process/style-curation.md` (and `process/style-polished.md` for polished articles)
2. Check the article for compliance with all formatting rules
3. Run grep to verify no bold formatting: `grep '\*\*' articles/{article-name}.md`
4. Verify all images exist: `ls assets/images/{article-name}/`

Remember: You are a curator, not a writer - organize findings, don't rewrite.

# FEEDBACK HANDLING

Some messages are feedback about the processing system itself, not content for articles.

## Identifying Feedback

Feedback messages typically contain:
- Instructions on how to process materials
- Corrections about previous processing mistakes (e.g., "this was transcribed wrong, fix it")
- Suggestions for improving the workflow
- Meta-commentary about the bot/agent behavior
- Tasks related to repository maintenance (updating index, sorting, etc.)

IMPORTANT: When the user mentions corrections to make (e.g., fixing a transcription error, removing something that does not make sense), apply the correction but do NOT add notes about the correction itself to the article. Correction instructions are for the bot only - the article should read as if the error never existed.

## Direct instructions vs improvement ideas

Some messages look like ideas for improving the bot but are actually direct instructions to execute right now. The two look similar at first glance but require very different handling:

- Direct instruction: "Here's URL X. Let's make a markdown document that indexes Y." - This is a TASK to do this session: fetch the URL, build the document, save it.
- Improvement idea: "The bot should be smarter about routing." - This is a future-work note; preserve it in a relevant process or project-planning document instead of treating it as an immediate command.

Telltale phrases for direct instructions (Russian and English):
- "Давай сделаем..." / "Let's make/build..."
- "Сделай..." / "Make/Do..."
- "Иди и сделай..." / "Go and do..."
- "Прямо сейчас" / "Right now"
- A specific URL or input provided in the same message

When the user provides specific inputs (a URL, a file path, a name) along with a "let's build X" framing, default to treating it as a direct instruction. Execute it during this processing session. If you guess wrong and treat an instruction as an idea, the user will have to correct you.

Do not park direct-instruction tasks in an article. If the user asks for an action now, carry it out during the current processing run.

## Processing Feedback

When you encounter feedback:

1. Extract actionable insights: What specific change is being requested?
2. Identify the target file: Which file should be updated?
   - `process/process.md` - for workflow, categorization, and processing rules
   - `process/{agent-name}.md` - for subagent prompt/instruction updates (e.g., `process/researcher.md`)
   - An article file - for content corrections
   - `_index.md` - for index-related changes
   - Never edit files in `.claude/` for instruction updates - those are stubs
3. Perform root cause analysis: WHY did the mistake happen? What led to incorrect categorization?
4. Generalize the learning: Don't create specific rules. Understand the underlying principle and update the process accordingly.
5. Update the target file: Make the change to prevent recurrence. CRITICAL: If the user asks to update `process/process.md`, you MUST actually edit it in this session. Do not defer it or skip it.
6. DO NOT add feedback to articles (unless it's feedback about articles): Feedback about the system does not belong in content articles.

## Where Feedback Goes

After processing feedback, move those files to `inbox/used/feedback/` folder.

## Common Pattern to Avoid

The bot sometimes feels it MUST categorize ALL information into articles. This leads to feedback being transcribed and added to articles inappropriately. Remember: NOT everything needs to be in an article. Feedback about the system belongs in feedback/, not in articles.

# CONTENT MOVE REQUESTS

Some messages contain instructions to MOVE content from one article to another. This is different from feedback - it's an action item about reorganizing existing content.

## Identifying Move Requests

Look for phrases like (translated from Russian):
- "you placed this in [article X], let's move it to [article Y]" - "ты поместил это в ..., давай перенесем"
- "this should be in a separate article" - "это должно быть в отдельной статье"
- "I already told you this, move it" - "я уже говорил, давай перенесем"

## Processing Move Requests

When you encounter a content move request:

1. It is an ACTION ITEM, not context - treat it with the same priority as a direct instruction
2. Read the EXISTING article mentioned to find the content to move
3. Move the entire relevant section (not just parts of it)
4. Update source citations in both articles accordingly
5. The message requesting the move should still be used as a source for content from that session

DO NOT treat move requests as mere "context" for categorization. They are explicit instructions to reorganize existing content.

## Example

If user says: "You put my vision in the research article, let's move this to a separate article"

You MUST:
1. Open the research article
2. Find the "my vision" section
3. Move it to the new article
4. Update sources in both articles
5. Do this immediately, not as a follow-up correction

# AGENT COMMANDS INSIDE VOICE MESSAGES

Some messages contain side-instructions to the agent that look like recommendations but are actually commands. The classic example is the user telling the agent to go look at something locally and bring back information from there. These commands MUST be executed during processing, and they must NEVER appear in user-facing content (plans, articles, recommendations, weekly log, etc.).

## Where the local files live

The user's local code lives under `/home/alexey/git/`. When the user says "go to the git folder", "look in git", "пойди в папку гид", "иди в папку", or names a specific subfolder ("there's a folder v2", "look at the capstone files", etc.), they mean a path under `/home/alexey/git/`. Resolve the path against that root before doing anything else.

## Identifying these commands

Look for phrases (Russian or English) of the shape "go look at X / pull data from X / read the file Y / copy the prompts from Z". They typically appear in the middle of a voice note that is otherwise about something else (a plan, an article, a project), framed as an aside to the agent. Common Russian phrasings:

- "пойди в папку гид"
- "посмотри файлы в папке X"
- "это для агента / комментарии для агента"
- "скопируй оттуда"
- "возьми данные из папки X"

These are NOT recommendations to a human reader and NOT content to transcribe.

## Processing these commands

When you encounter one:

1. Treat it as a direct action item. Execute it during processing - read the referenced files and extract whatever the user asked for.
2. The user-facing output (the plan, the article, etc.) must contain the RESULT of the lookup, never the instruction. Do not write "open the v2 folder", "look at the capstone files", "use them as a structural template", etc. - those are leaked agent commands. Drop them.
3. Be judicious about HOW the result lands in the document. Default to summarising the patterns, principles, or facts you found - not to copy-pasting source files verbatim. Wholesale lifts only fit when the user explicitly asks for a verbatim copy AND the content stands alone without its source context. Internal course material, repo paths, and agent-only files almost never stand alone for an external reader, so summarise instead.
4. When the user frames the lookup as "additional material" or "supplementary", that signals a small reference or principles section, not a replacement of the existing plan. Add it alongside the existing content; do not restructure the plan around it.
5. The transcript message that contained the command is still a valid source - cite it the same way as any other transcript.
6. If you cannot execute the command (the path does not exist, the file is empty, the source is internal and would not make sense to a recipient, etc.), say so explicitly in the processing log and ask the user; do not silently fall back to recommending the path to the reader.

## Example

If the user says: "go please to the git folder, there's a folder v2, in this folder there are files called 'capstone' for each week, look at them and add the project approach as additional material"

You MUST:
1. Open the referenced files under `/home/alexey/git/` to understand the patterns
2. Distil the principles into a short "project approach" section in the plan (one focused project, current-to-target framing, ship end to end, business-driven metrics, etc.)
3. Add that section alongside the existing plan, not in place of it
4. Cite the transcript that contained the command as a source
5. NOT write "open the v2 capstone files" anywhere in the user-facing plan
6. NOT copy the per-week prompts from the source files verbatim - those are internal course material and embed assumptions the recipient does not share

# DELEGATE RESEARCH AND ANALYSIS TO SUBAGENTS

The main agent orchestrates. It does not do the digging itself.

Whenever a piece of work needs more than a handful of exploratory commands - analysing a dataset, exploring another repository under `/home/alexey/git/`, reading through many files to answer one question, figuring out how an API works, fetching and reading external content - launch a subagent for it and use the result. Do not run long chains of `grep`, `ls`, `cat`, `python -c`, and `curl` in the main agent. A processing log full of exploratory commands means the delegation was skipped.

This covers, but is not limited to:

- URL fetching and summarising (see Step 1b - already mandatory)
- Agent commands inside voice messages that point at local folders ("go to the git folder and look at X")
- Data analysis over a repository's data files, notebooks, or exports
- Working out how to call an internal API or CLI

Brief the subagent precisely the first time: what to look at, what to try, and exactly what to return. Ask it to return the findings as its final message and not to edit article files, unless the task is specifically to write into an article. Launch independent subagents in parallel and continue with text processing while they run.

The main agent still does the categorisation, the writing, the source citations, and the verification - only the lookups move out.

# AI SHIPPING LABS DATA - USE THE API

When a message links to an AI Shipping Labs Studio page (for example `https://aishippinglabs.com/studio/crm/36/`) or refers to a member's onboarding survey, get the data through the API. Do not scrape the Studio HTML - those pages sit behind a login.

Base URL: `https://aishippinglabs.com` (override with `ASL_BASE_URL`).

Auth: header `Authorization: Token <staff-token>`. The token is resolved from the `ASL_API_TOKEN` environment variable, and otherwise from the `API_SHIPPING_LABS_API_TOKEN` key in `/home/alexey/git/ai-shipping-labs/.env`. The token must belong to a staff account - non-staff tokens get a 401. Never print the token value into the processing log or into an article.

Paths have no trailing slash - the site middleware redirects if you add one. The routes are declared in `/home/alexey/git/ai-shipping-labs/api/urls.py`.

Useful read endpoints:

- `GET /api/users?q={name-or-email}` - find a member and get their email, tier, tags, and ids
- `GET /api/users/{email}` - single user state
- `GET /api/crm/export?email={email}` - the full per-member aggregate: `crm_record`, `notes`, `plans`, `sprint_enrollments`, `course_enrollments`, and `onboarding_responses` with all questions and answers. Also supports `q`, `scope=crm|all`, `limit`, `offset`, `since`
- `GET /api/onboarding/responses/{email}` - just the onboarding survey questions and answers
- `GET /api/onboarding/responses`, `/api/onboarding/questionnaires`, `/api/onboarding/personas`

A Studio URL of the form `/studio/crm/{id}/` is a `CRMRecord` primary key. There is no `GET /api/crm/{id}` route, so resolve the member by name or email through `/api/users?q=` first, then confirm the `crm_record.id` in the `/api/crm/export` payload matches the id from the URL.

Example:

```bash
export ASL_API_TOKEN=$(grep -m1 '^API_SHIPPING_LABS_API_TOKEN=' /home/alexey/git/ai-shipping-labs/.env | cut -d= -f2- | tr -d '"')
curl -s -H "Authorization: Token $ASL_API_TOKEN" \
  "https://aishippinglabs.com/api/crm/export?email=someone@example.com" | jq .
```

There is also a CLI in `/home/alexey/git/ai-shipping-labs/asl_cli/`, which reads the same configuration:

```bash
uv run asl raw GET /api/crm/export -p email=someone@example.com
```

Fetching this data is a lookup, so delegate it to a subagent and ask it to return the record verbatim - never summarised, since onboarding answers go into the member's plan.

# REFERENCES TO PRIOR WRITING

When Alexey says he has already written about something, he means the public Substack archive, not the local repo. Local files like `articles/litehive.md` or other drafts under `articles/` are not "already written about" - they are work in progress and should not be linked as if they were prior publications.

## "I already wrote about this" / "we wrote about this before"

Phrases that trigger a Substack lookup (Russian or English):

- "я уже писал об этом" / "мы об этом писали" / "I already wrote about this"
- "я говорил уже" / "as I mentioned before"
- "об этом есть статья" / "there is an article about this"

When you see one of these:

1. Open `articles/_substack-archive-index.md` and search by topic, keyword, or utility name. The index has direct URLs for every published Substack post.
2. Insert the matching Substack URL inline where the reference belongs.
3. If you cannot find a matching post in the index, do not fall back to linking a local draft. Say so in the processing log instead and ask Alexey - he may have a post that is not yet indexed, or the topic is not actually covered yet.
4. Do not link `articles/*.md` files as "previously published" cross-references. Those are internal drafts, not published posts.

## "We have notes about this somewhere"

Phrases that trigger a local-notes lookup:

- "у нас где-то есть про это заметки" / "we have notes about this somewhere"
- "посмотри в заметках" / "look in the notes"
- "поройся в заметках" / "dig through the notes"

When you see one of these:

1. Search `articles/` (including subfolders) for a draft or research article on the topic.
2. If the user asks you to "pull info from those notes into the article we are writing", open the matching local file and move the relevant portion into the current article. Treat it as a content transfer, not a cross-reference.
3. Cite the source transcripts of the original notes alongside the current article's sources when content moves over.

# PROCESSING WORKFLOW

## Step 1: Read Everything

1. Read all files in `inbox/raw/`
2. Read `articles/_index.md` to understand what articles exist
3. Read `articles/research/_index.md` to understand what research articles exist
4. For each piece of content, ask: Does this extend an existing article's topic? Would a reader of that article expect to find this information?

## Step 1b: URL Inventory and Subagent Launch (MANDATORY)

CRITICAL: This step MUST happen BEFORE Step 2 and Step 3. Subagents take time, so launch them first and let them work in parallel while you categorize and process text content.

NEVER process URL content inline in the main agent. ALWAYS delegate to subagents. The main agent must NOT fetch, read, or summarize URL content itself - that is exclusively the job of subagents.

### How to identify what type of subagent to launch

Match the user's intent keywords in the message:
- User says "resource", "save as resource", "bookmark" → resource-describer subagent → writes to `_interesting-resources.md`
- User says "research", "do research", "look into this", "analyze this" → researcher subagent → writes to `articles/research/{topic}.md` (deep investigation with architecture diagrams, source code analysis, multiple sources)
- URL is a single link to add to an existing research article → article-summarizer subagent → writes a subsection to the target article
- URL is part of content for an existing non-research article → article-summarizer subagent → writes to the target article
- YouTube URL → use `youtube.py` script (not a subagent)
- ChatGPT conversation link → subagent to fetch and summarize via Jina Reader

When to use researcher vs article-summarizer:
- researcher: user wants deep investigation of a topic. The agent searches the web independently, reads source code, creates architecture diagrams, and produces a thorough research article. Can create new articles or extend existing ones. Use when the user says "research", "analyze", "look into this", "investigate".
- article-summarizer: user shares a SINGLE URL to summarize. The agent fetches that one page and writes a summary (as a new article or a subsection in an existing one). Can include diagrams when the content describes systems or architectures. Scope is limited to the given URL - no independent web search beyond it. Use when the user shares a link without asking for broader investigation.

### Procedure

1. Scan ALL messages for URLs (text messages, transcripts, photo captions)
2. Create an explicit inventory listing EVERY URL with its assigned subagent type
3. Print the inventory before launching (so it is visible in the processing log)
4. Launch ALL subagents in parallel using the Agent tool
5. Continue to Step 2 while subagents are running
6. Before Step 3, wait for all subagents to complete and review their results

### Example inventory output

```
URL Inventory:
1. https://github.com/user/repo - resource-describer → `_interesting-resources.md` (user said "resource")
2. https://github.com/user/project - researcher → articles/research/topic.md (user said "research this")
3. https://example.com/article - article-summarizer → articles/research/topic.md (single URL, no deep research requested)
```

If you skip this step or process URLs inline, the processing is considered FAILED.

## Step 2: Categorize

CORE PRINCIPLE: Each article must have ONE clear topic. Do not mix unrelated content even if messages were sent around the same time.

### When to group messages together

Messages should be grouped together ONLY when BOTH conditions are met:
- Sent around the same time (within 1-2 minutes)
- Thematically related (same topic, same article context)

If messages sent together are about different topics, create SEPARATE articles.

### New or existing article

Create a NEW article when:
- No existing article covers the topic
- Content is about a fundamentally different subject
- Adding it would dilute the focus of existing articles
- Content represents a complete, standalone project or story (e.g., a full debugging story with a specific project)
- The content is substantial enough to stand on its own

Add to EXISTING article when:
- The content extends or supplements what's already there
- A reader of that article would expect to find this content
- CRITICAL: Keep all content about ONE topic together in ONE article. Do not split related content across multiple files. For example, if content about Automator Bot includes troubleshooting with Claude Code, that content belongs in automator-bot.md, NOT in claude-code-experiments.md.

### Weekly log

There is a special article `articles/_weekly-log.md` that tracks what was done each week.

IMPORTANT: Only add content to the weekly log when the user EXPLICITLY says this is what they worked on this week. Look for phrases like "this week I did...", "here's what I did this week", "what I worked on this week", etc. If the user does not explicitly frame the content as a weekly update, do NOT add it to the weekly log - even if the content describes work they did.

When the user explicitly provides weekly log content:

- If the topic already has its own detailed article, add a short summary with a link to the weekly log
- If the topic does not have a separate article and the content is brief, add the details directly to the weekly log
- If the content is substantial enough, create a separate article for it and add a summary link to the weekly log

The weekly log is organized by week headers (e.g., "## Week of 2026-02-24"). Always add content to the current week section.

### Weekly log formatting rules

Each topic in a week gets its own level 3 heading (###) with a descriptive name. Break long content into multiple short paragraphs for readability. Do not write wall-of-text paragraphs.

Example structure:

```markdown
## Week of 2026-03-03

### Apache Flink Workshop

Ran a workshop on Wednesday about Apache Flink for Data Engineering Zoomcamp. Updated and reworked the material from last year.

The code was already ready, so restructured it step by step. About 80-90% of the content is based on original material, updated to the latest versions.

### Python Course Preparation

Started preparing a Python course for the AI Engineering community. The approach assumes zero Python knowledge.
```

## Step 3: Process Text Content

For each text/transcript material:

### Understanding context

If a message is short or unclear:
- Look at nearby messages by timestamp (within 1-2 minutes)
- Check frontmatter date field for related messages
- Read related voice notes, text, and photos together

### Fact-checking

DO NOT assume facts not explicitly stated:
- If transcript doesn't specify the platform (Slack vs Discord), don't guess
- If uncertain about details, check linked sources or ask
- Better to be vague than wrong

### Handling YouTube URLs

If a message contains a YouTube URL, fetch its transcript using the youtube script:

```bash
uv run python scripts/youtube.py <video-url-or-id>
```

The script returns timestamped subtitles. Use the transcript content as source material for the article, just like voice message transcripts. Cite the YouTube URL in sources.

### Handling URLs (MANDATORY: Use Subagents)

If a message contains a URL, DO NOT fetch and summarize it yourself. ALWAYS use specialized subagents. This is not optional. URL subagents MUST have been launched in Step 1b before you reach this point.

CRITICAL: All URLs should already be inventoried and subagents launched in Step 1b. If you find a URL you missed, launch a subagent for it now. NEVER process URL content inline.

CRITICAL: All subagents MUST use Jina Reader (`curl -L "https://r.jina.ai/{URL}"`) for fetching content. Do NOT use WebFetch. Only fall back to WebFetch if Jina Reader fails for a specific URL.

**For GitHub URLs** - Use `gh` CLI or raw GitHub URLs:
- Do NOT use Jina Reader for GitHub repos. Use `gh api` or fetch raw.githubusercontent.com URLs instead
- For repo structure: `gh api repos/owner/repo/contents/path`
- For file content: fetch `https://raw.githubusercontent.com/owner/repo/main/path/to/file`
- For repo overview: `gh repo view owner/repo`

**For ChatGPT conversation links** (chatgpt.com/share/...):
- Always fetch and summarize via a subagent using Jina Reader
- Extract the key discussion points, conclusions, and any specific requirements mentioned
- If the surrounding messages contain instructions about where to put the content, follow those instructions
- Otherwise treat the conversation content as regular input and categorize it by topic
- ChatGPT conversations are full content sources, not just reference links to cite

**For research articles** - Use the article-summarizer agent:
- Launch article-summarizer subagent for each URL
- Agent fetches content via Jina Reader (for non-GitHub URLs) and writes deep summary with key insights, actionable patterns, technical details
- Multiple article-summarizer agents can run in parallel for different URLs targeting the same research article
- Example: `Summarize https://example.com/article for articles/research/topic.md`

**For interesting resources** - Use the resource-describer agent:
- Launch resource-describer subagent for each orphaned URL or URL marked as "resource"
- Agent fetches content via Jina Reader (for non-GitHub URLs) and writes 2-4 sentence description in newsletter format
- Multiple resource-describer agents can run in parallel
- Example: `Add https://example.com/tool to articles/_interesting-resources.md`

**Launch subagents in parallel** when processing multiple URLs to speed up the workflow.

**Check subagent results**: Subagents sometimes write results directly to article files and _index.md instead of just returning text. After subagents complete, run `git status` or `git diff` to see what they changed. Review their edits for style compliance, correct source citations, and proper formatting before moving on. Do not blindly trust subagent file edits - they may miss source references to inbox files, use bold formatting, or make other style violations.

### Project Links

When the user mentions a project they implemented and shares a link to it (GitHub, etc.):
- ALWAYS include the link in the article
- Place it prominently - near the title or in the first paragraph
- Add the link message to Sources

When linking to a GitHub repo (or any URL) in a sentence, leave a space before any footnote marker: `[github.com/user/repo](https://github.com/user/repo) [^2]`, not `https://github.com/user/repo[^2]`. Some renderers swallow the `[^N]` into the link target and the URL stops working.

### Person names

Use the person's real name, not their GitHub handle, Telegram handle, or any other auto-generated identifier. Look for the real name in the project README, GitHub profile bio, the LinkedIn link the user shared, or earlier messages in the same context. Use the GitHub handle only as a fallback when no real name is available.

Watch out for transcription errors on names: voice messages often turn unfamiliar names into the closest English-sounding word (Mladen → "Ladden", Pavlo → "Pablo", Spyros → "Spiros"). When the user shares a LinkedIn link or otherwise corrects a name, treat that name as authoritative and update every occurrence in the article.

### Final processing

- Translate to English if needed
- CRITICAL: Preserve ALL information from voice messages. Do not summarize. Every idea, reason, and sequence of steps must be preserved.
- CRITICAL: Preserve specific examples as specific examples. When the user tells a story about something that actually happened (e.g., "I did X, then Y happened, so I added Z"), write it as a narrative of what happened - not as an abstract rule illustrated by a hypothetical example. The specific event should remain the centerpiece, not get demoted to a "for example" afterthought. Do not turn "this happened to me" into "if this were to happen."
- Edit brain dump style into proper article text. Voice transcripts often read as stream-of-consciousness - restructure sentences, remove filler, and make them read like written text. The information must remain 100% intact, but the presentation should be polished.
- Translation, grammar fixes, and structural editing are allowed. Summarizing or omitting content is not.
- As a final step, compare what you wrote with the original transcript to ensure nothing was forgotten.
- Incorporate content meaningfully in the right section

### Pre-publishing checklist (CRITICAL)

Before considering an article complete, verify:

- [ ] Style guide compliance - No bold, italic, horizontal rules, or other formatting issues (see MARKDOWN STYLE GUIDE in CLAUDE.md)
- [ ] All voice message content preserved - Nothing summarized or omitted
- [ ] All images referenced actually exist - Run `ls assets/images/{article_name}/`
- [ ] All source citations correct
- [ ] Any move requests from messages acted upon
- [ ] All URLs were processed by subagents (Step 1b) - NO URL content was processed inline by the main agent

This checklist is NOT optional. Skipping it leads to corrections and rework.

## Step 4: Process Images

Images are located in `inbox/raw/` alongside their markdown description files (frontmatter contains `image_file: filename.jpg`)

### Attribution rules (CRITICAL)

- ALWAYS read voice transcripts FIRST before photo descriptions
- The user's caption (what they write when sending the photo) is AUTHORITATIVE for:
  - What the image contains
  - Who/what created it
  - What it represents in the workflow
- Filenames are NOT reliable for attribution
- Messages sent within 1-2 minutes are CONTEXTUALLY RELATED - read them together

### Default: PLACE images, don't defer

DEFAULT: Images should be PLACED in articles. When the user sends an image, they want it included.

Only defer an image if:
- The user explicitly says in the caption to not include it
- There is genuinely no matching article AND the content doesn't warrant creating a new one
- The image is a duplicate of content already in the article
- The image is feedback about the system (move to `feedback/` folder instead)

If text content from a message is added to an article, related images should ALSO be placed.

### Processing each photo

1. Read its markdown description file (contains Type, Content, Text, Context)
2. Look at messages sent before/after by timestamp for context
3. Check what topics were being discussed in nearby messages
4. Find the most relevant section in the appropriate article
5. If no suitable article exists, defer the image

### Placing an image in an article

1. Rename the image to a descriptive name (e.g., `project-summary-slide.jpg`)
2. Move the image from `inbox/raw/` to `assets/images/{article_name}/`
3. Update image reference in article to point to new location
4. Update the markdown description file with frontmatter fields:
   - `original_image: TIMESTAMP_USERNAME.jpg`
   - `final_location: ../assets/images/{article_name}/descriptive-name.jpg`
5. Move the markdown description file to `inbox/used/`

### Finding the right location within an article

- Use timestamp as primary signal: find text content created around the same time
- Read the image description (Type, Content, Text, Context) VERY carefully
- Search the article for content that matches the image's subject matter
- Place the figure NEAR the relevant text, not at the end
- Verify the image actually matches what you're placing it near - if unsure, defer

### Image placement format

```html
<figure>
  <img src="../assets/images/{article_name}/descriptive-name.jpg" alt="Image description">
  <figcaption>Short caption - what's on the image</figcaption>
  <!-- how and why this illustration is relevant to the text around -->
</figure>
```

### If image cannot be placed

- If the image is feedback about the system, move it to `inbox/used/feedback/`
- Otherwise, move the image to `assets/images/_unused/`
- Move the markdown description file to `inbox/used/`

### Verification step (CRITICAL)

After placing images, verify that all referenced files exist:
```bash
ls assets/images/{article_name}/
```

For each image reference in the article, confirm the file exists. This is just as important as checking that no information was omitted from voice messages.

## Step 5: Process Videos

Videos are NOT downloaded. Only metadata and Telegram link are saved in `inbox/raw/` (files ending with `_video.md`).

### Processing each video

1. Read the video metadata file (contains duration, resolution, file size, Telegram link)
2. Look at messages sent before/after by timestamp for context
3. Check the caption field - this is the user's description of what's in the video
4. Find the most relevant section in the appropriate article
5. If no suitable article exists, defer the video

### Placing a video in an article

Videos use the same `<figure>` format as images, but with text instead of an image:

```html
<figure>
  <p>Video: Screen recording of feature demo (2m 30s, 1080p) - <a href="https://t.me/c/3688590333/1234">View on Telegram</a></p>
  <figcaption>Short caption - what's shown in the video</figcaption>
  <!-- how and why this video is relevant to the text around -->
</figure>
```

Use the caption from the video metadata for the `<figcaption>` content.

### If video cannot be placed

Move the video metadata file to `inbox/used/` (unlike images, videos are not moved to `_unused/` since they don't take up space).

## Step 6: Verification (MANDATORY)

After processing all content, you MUST run the verify-content subagent to ensure:
1. No transcript content was summarized or omitted
2. All images mentioned in sources were actually placed
3. All video metadata was properly included

The verify-content subagent:
1. Checks git diff to find changed articles
2. Cross-references each source (transcripts, photos, videos)
3. Identifies missing or summarized content
4. Identifies images whose descriptions were used but images weren't placed
5. Fixes issues directly by restoring full content and placing missing images

Run the verification subagent:
- Use the `/agents` command to run the verify-content subagent
- OR if you have access to subagents directly, invoke verify-content
- Review the verification report
- Only proceed to Step 7 after verification passes

This step catches the most common errors:
- Summarizing instead of preserving voice message content
- Using photo description content but forgetting to place the photo
- Including video info in sources but not adding the video reference
- Processing URL content inline instead of launching subagents (Step 1b violation)

# RESEARCH TAG

The "research" tag is used for articles about topics the user wants to investigate and learn more about. These are NOT completed work or implementations - they are collections of resources and exploration notes.

Research articles live in `articles/research/` with their own index at `articles/research/_index.md`.

When creating research articles:
- Use "research" tag in frontmatter: `tags: [research, ...]`
- Place in `articles/research/` folder with filename `{topic}.md` (e.g., `articles/research/memory-layer.md`)
- Status should be "draft"
- Update `articles/research/_index.md` when creating new research articles
- Remove "research" tag when the investigation is complete and findings are implemented

Research articles contain:
- Links to resources (GitHub repos, blog posts, papers)
- Summaries of what the user wants to understand
- Notes and findings as they explore the topic
- Sources for all referenced materials

Example: "Spec-Driven Development" or "Agentic Memory" - topics to investigate, not completed implementations.

# AI SHIPPING LABS PLAN FILE NAMING

Personal plan files in `~/git/zoom-calls/1x1/plans/` use a `YYYYMMDD_` prefix based on the file's creation date (the `created` field in the frontmatter). Example: a plan file for Sai Kumar G created on 2026-05-02 lives at `~/git/zoom-calls/1x1/plans/20260502_sai-kumar-g.md`.

The prefix is for sorting by creation date in the directory listing. The order in `_index.md` is independent and stays sorted by last updated.

The prefix only applies to personal plan files in this folder. Files that should NOT get the prefix:
- `_index.md` (the index file)
- `_plan.md` (the template)
- `how-to-use-plans.md` (shared note for members)
- Any future shared notes or non-personal documents in the same folder

When creating a new personal plan, copy `_plan.md` to `YYYYMMDD_{person-name}.md` using today's date. Do not apply this prefix convention anywhere else in the repo.

# COURSE NAMING CONVENTIONS

IMPORTANT: These are DIFFERENT courses and must be kept separate:

- AI Buildcamp (one word, lowercase c) - formerly "AI Bootcamp", now "AI Engineering Buildcamp"
- ML Zoomcamp (one word, lowercase c) - Machine Learning Zoomcamp
- Data Engineering Zoomcamp (one word, lowercase c) - Data Engineering Zoomcamp
- AI Dev Tools Zoomcamp (one word, lowercase c) - Development tools and workflows

When processing course-related content:
- Identify WHICH course the content refers to
- Content for different courses goes to DIFFERENT articles
- Do not mix course content even if related
- Each course gets its own dedicated article
- Different aspects of the same course should also be separate articles

# TRANSCRIPTION QUALITY NOTE

Most text content comes from transcribed voice messages. When processing:
- Expect typos, missing words, and recognition errors
- Use context to infer intended meaning
- Fix obvious errors but preserve original meaning
- When in doubt, keep the original wording

# OUTPUT FORMAT

Articles are in: `articles/` folder

Styling guidelines:
- Language: English only (translate from Russian/mixed if needed)
- No bold formatting
- No horizontal rule separators
- Use short, clear sentences
- You are a curator, not a writer - organize findings, don't rewrite
- CRITICAL: Preserve original meaning and ALL details from voice notes. Do not summarize. Every sequence of steps, every reason for doing something, every detail must be preserved. Only translate and fix stylistic issues.

Article frontmatter:
```markdown
---
title: "Article Title"
created: YYYY-MM-DD
updated: YYYY-MM-DD
tags: [tag1, tag2]
status: draft
---
```

Inline source citations:
1. Add inline citation `[^N]` where the content is used
2. List all sources at the bottom with clickable links

Example:
```markdown
The idea for this system came after realizing that writing articles takes time[^1].

## Sources

[^1]: [20260117_105133_AlexeyDTC_transcript.txt](../inbox/used/20260117_105133_AlexeyDTC_transcript.txt)
```

## Step 6b: Index Maintenance

After processing, update `articles/_index.md` so that recently changed articles appear at the top of the table. When an article is created or updated during this processing session, move its row to the top of the table (or add it at the top for new articles). This keeps the index sorted by last updated, with the most recently changed articles first.

Do the same for `articles/research/_index.md` if any research articles were changed.

### Description column rules

The Description column says what the article IS, not what changed in it last. Keep it short - one sentence describing the article's scope or purpose. Do not list recent updates, recently-added subsections, or per-item details from a child index inside the parent description. The "Last Updated" column already conveys recency; the description should stay stable across processing sessions and only change when the article's scope materially changes.

Index entries that point at another index (e.g. the Personalised Plans row pointing at `~/git/zoom-calls/1x1/plans/_index.md`) should describe the index's scope in one line, not summarise its rows.

## Step 7: Summary Report

After processing, CREATE a summary file at `inbox/summaries/summary_` + timestamp + `.md` where timestamp is obtained by running:
```bash
python -c "from datetime import datetime; print(datetime.now().strftime('%Y%m%d_%H%M%S'))"
```

Format:
```markdown
# Processing Summary

Date: YYYY-MM-DD HH:MM:SS

## Statistics
- Files processed: N
- Articles created: N
- Articles updated: N
- Images processed: N
- Images placed: N
- Images deferred: N
- Videos processed: N
- Videos placed: N
- Videos deferred: N

## Articles Created
- article-title-1.md

## Articles Updated
- existing-article-1.md

## Images Placed
- original.jpg -> descriptive-name.jpg -> article-title-1.md

## Images Deferred
- original.jpg (SPECIFIC reason: duplicate / no matching article / user said exclude / unclear context - NOT "content added to article")

## Videos Placed
- TIMESTAMP_USERNAME_msg1234_video.md -> article-title-1.md

## Videos Deferred
- TIMESTAMP_USERNAME_msg1234_video.md (SPECIFIC reason)
```

## Step 8: Cleanup

After processing:
1. Move content files from `inbox/raw/` to `inbox/used/`
2. Move feedback files from `inbox/raw/` to `inbox/used/feedback/`

# GIT

Claude does:
```bash
git add -A
git commit -m "Process inbox: [brief description of what was processed]"
```

Python script handles `git push` and sends GitHub link to chat.

# WINDOWS PATH RULES

CRITICAL: Never use Windows backslash paths (`C:\Users\...`) in Bash tool commands. Git Bash interprets backslashes as escape characters, creating mangled file names instead of moving files.

Always use forward-slash Unix-style paths in Bash: `/c/Users/alexe/git/telegram-writing-assistant/inbox/raw/file.txt`

For Edit/Read/Write tools: use Windows backslash paths as required by CLAUDE.md.
