# Telegram Writing Assistant

![17698041000364903691004859085197](https://github.com/user-attachments/assets/a5c0f75b-dd1c-4ad1-965a-e1296edcb237)


A drafting system for writers, developers, and creators who regularly publish articles or newsletters. It gets you from scattered thoughts to publishable articles.

You send thoughts to a telegram bot that saves everything locally, processes it with Claude, and organizes it into articles.

## How It Works

1. Create a Telegram bot and add it to your channel
2. Send materials to the bot (text, voice, images, videos)
3. Bot saves everything locally to `inbox/raw/`
4. Run `/process` command to organize materials
5. Claude analyzes accumulated materials
6. Updates existing articles or creates new ones
7. Commits to GitHub
8. Sends commit link back to Telegram

## Workflow Philosophy

Brain dump → Draft → Publish → Delete

### 1. Brain Dump Phase

When you're working on something, having ideas, or want to capture thoughts:

- Send voice notes with ideas, thoughts, random bits of information
- Drop links (they'll be fetched and summarized during processing)
- Send screenshots or photos
- Share videos (metadata + Telegram link saved)
- Don't worry about organization - just get it out of your head

Think of this as your "working memory" - a place to dump raw thoughts.

### 2. Article Formation Phase

Run `/process` - Claude automatically groups related materials into articles:

- Articles form organically from your scattered inputs
- Source citations included, so you know where each idea came from
- Messages sent within ~1-2 minutes are analyzed together

Over time, articles take shape from your accumulated brain dumps.

### 3. Draft Phase

When an article feels "ready":

- The article is already structured (headings, sections, sources)
- Edit it: polish the content, fix structure, add your voice

### 4. Publish and Delete Phase

- Publish wherever you want: blog, newsletter, documentation site
- Once published, delete the article from this repo
- Use the `/delete` command (planned) to remove article + all references (images, assets)


## Setup

1. Clone the repo
2. Install dependencies:

```bash
uv add python-telegram-bot groq python-dotenv httpx
```

3. Create a Telegram bot via [@BotFather](https://t.me/botfather) and get the bot token

4. Add the bot to your Telegram channel/chat and make it an admin

5. Create `.env` file:

```env
TELEGRAM_BOT_API_KEY=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
GROQ_API_KEY=your_groq_key
# Optional; defaults to Groq's Qwen 3.6 vision model
VISION_MODEL=qwen/qwen3.6-27b
# Optional; Claude model used by the process command
CLAUDE_MODEL=claude-opus-4-6
```

   - `TELEGRAM_BOT_API_KEY`: Token from BotFather (starts with `123456789:ABC...`)
   - `TELEGRAM_CHAT_ID`: Numeric chat ID (e.g., `-1001234567890`)
     - Get this by forwarding a message from the chat to [@GetMyIdBot](https://t.me/GetMyIdBot)
     - Or use the Telegram API: `https://api.telegram.org/bot<token>/getUpdates`
   - `GROQ_API_KEY`: Get from [console.groq.com](https://console.groq.com)
   - `VISION_MODEL`: Groq vision-capable model ID (defaults to `qwen/qwen3.6-27b`)
   - `CLAUDE_MODEL`: Claude model the process command runs (defaults to `claude-opus-4-6`). Pinned to a version rather than a family alias so the writing voice stays stable when new models ship.

6. Run the bot:

```bash
uv run python main.py
```

### Restarting the production bot

The production process is managed by Bot Master. To restart only this bot after
deploying a code or configuration change:

```bash
/home/alexey/bots/bot-master/.venv/bin/bot-master
```

Select `writing-assistant` with the arrow keys (or `j`/`k`), press `r`, and wait
for its status indicator to return to running. Press `q` to close the TUI; the
daemon and bots continue running.

Verify the restarted process and recent startup logs with:

```bash
systemctl status bot-master --no-pager
tail -n 50 /home/alexey/bots/bot-master/logs/writing-assistant.log
```

Do not run `uv run python main.py` alongside Bot Master in production, because
that would start a second Telegram poller using the same bot token.

Keep the running bot's `.venv` directory in place. If it disappears, restore it
with `uv sync --locked` in the deployment checkout, then restart only
`writing-assistant` through Bot Master. Downloads retain their HTTPS trust roots
in memory so they can continue if the on-disk CA bundle disappears.

Claude authentication failures stop processing immediately without resuming the
failed session. Run `claude auth login` as the bot's operating-system account,
using the same `CLAUDE_CONFIG_DIR` as the bot if configured, then retry `/process`.
An access token without a refresh token cannot renew itself. Never paste tokens
into Telegram or logs. Authentication failure leaves inbox notes in place.

## Bot Commands

- `/start` - Start the bot
- `/status` - Show inbox status
- `/process` - Process accumulated materials with Claude

## Project Structure

```
telegram-writing-assistant/
├── articles/           # Generated articles
├── inbox/
│   ├── raw/           # New materials (text, transcripts, photos)
│   ├── used/          # Processed materials
│   └── summaries/     # Processing summaries (not pushed to git)
├── assets/
│   └── images/        # Organized by article name
├── claude_runs/       # Claude run logs (not pushed to git)
├── .claude/
│   └── commands/
│       └── process.md # Claude processing instructions
├── scripts/
│   ├── check-links.py # Broken link checker
│   └── cleanup.py     # Orphaned file cleanup
├── main.py            # Telegram bot
└── .env               # API keys (not pushed to git)
```

## YouTube Transcripts

Fetch YouTube video transcripts via the `/fetch-youtube` command:

```
/fetch-youtube https://www.youtube.com/watch?v=VIDEO_ID
```

Transcripts are cached locally in `~/.cache/youtube_transcripts/`.

If YouTube blocks requests from your server's IP, set `OXYLABS_PROXY_URL` in `.env` to route requests through an Oxylabs residential proxy:

```env
OXYLABS_PROXY_URL=http://username:password@pr.oxylabs.io:7777
```

## Voice Transcription

Voice messages are transcribed using Groq's Whisper API. The `.ogg` files are deleted after transcription - only the text transcript is kept.

## Image Processing

Images are analyzed using Groq Vision to generate descriptions. When placed in articles:
- Images are renamed to descriptive names based on content
- Placed in `assets/images/{article_name}/`
- Unused images go to `assets/images/_unused/`

For running GitHub projects and preparing article figures, see [the project screenshot guide](process/project-screenshot-guide.md).

## Video Handling

Videos are NOT downloaded (to save storage and bandwidth). Instead:
- Metadata is saved (duration, resolution, file size)
- A Telegram link to the original message is included
- Caption and message text are preserved
- Context from surrounding messages helps identify video content

The Telegram link format is `https://t.me/c/{chat_id}/{message_id}` - this allows you to quickly jump to the original video in Telegram to view it when needed.

## Link Checking

Articles reference source files in `inbox/used/` and images in `assets/images/`. Run the link checker to find broken references:

```bash
python scripts/check-links.py          # report broken links
python scripts/check-links.py --fix    # auto-fix where the file is found elsewhere
```

The script categorizes broken links as fixable (file found in a different location), not found (file missing from the repo), or ambiguous (multiple matches).

## Cleanup

Over time, inbox files and images accumulate that are no longer referenced by any article. Run the cleanup script to find and remove them:

```bash
python scripts/cleanup.py              # dry-run: show orphaned files
python scripts/cleanup.py --delete     # actually delete them
python scripts/cleanup.py --older-than 14          # only files older than 14 days
python scripts/cleanup.py --mode git --since HEAD~10  # focus on recently orphaned files
```
