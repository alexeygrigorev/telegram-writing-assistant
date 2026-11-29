import asyncio
import base64
import os
import re
import ssl
import subprocess
import textwrap
import time
import traceback
from datetime import datetime
from pathlib import Path

import httpx
from dotenv import load_dotenv
from groq import Groq
from telegram import Update, MessageEntity
from telegram.constants import MessageEntityType
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from claude_runner import ClaudeRunner
from message_queue import MessageQueue
from progress_tracker import ProgressTracker
from session_retrier import SessionRetrier

# Load environment variables
load_dotenv()



# Configuration
TELEGRAM_BOT_API_KEY = os.getenv("TELEGRAM_BOT_API_KEY")
TELEGRAM_CHAT_ID = int(os.getenv("TELEGRAM_CHAT_ID"))
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
VISION_MODEL = os.getenv("VISION_MODEL", "qwen/qwen3.6-27b")
REPO_PATH = Path.cwd()
INBOX_RAW = REPO_PATH / "inbox" / "raw"
INBOX_USED = REPO_PATH / "inbox" / "used"
ASSETS_IMAGES = REPO_PATH / "assets" / "images"
ARTICLES_DIR = REPO_PATH / "articles"
LOGS_DIR = REPO_PATH / "claude_runs"

# Network settings: Telegram and file downloads occasionally time out, so every
# network call goes through with_retries() with exponential backoff.
NETWORK_TIMEOUT = 60.0
MAX_RETRIES = 3
# Load trust roots while the deployment environment is intact. A long-running
# bot must not reopen a removed virtualenv's certifi file for every download.
DOWNLOAD_SSL_CONTEXT = ssl.create_default_context()

# Initialize Groq client
groq_client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None


def is_non_retryable(error: Exception) -> bool:
    """Errors that will fail the same way no matter how often we retry."""
    error_text = f"{type(error).__name__}: {error}"
    return "Forbidden" in error_text or "BadRequest" in error_text


async def with_retries(label: str, operation, max_retries: int = MAX_RETRIES):
    """Run an async operation, retrying timeouts with exponential backoff.

    Args:
        label: Name used in log lines (e.g. "voice.get_file")
        operation: Zero-argument async callable to run
        max_retries: Total number of attempts before giving up

    Returns:
        Whatever the operation returns.

    Raises:
        The last exception if every attempt failed, or immediately for errors
        that are not worth retrying (Forbidden, BadRequest).
    """
    for attempt in range(max_retries):
        try:
            return await operation()
        except Exception as e:
            error_name = type(e).__name__
            # HTTP errors can include Telegram download URLs containing tokens.
            error_msg = "operation failed"

            if is_non_retryable(e):
                print(f"[{label}] Non-retryable error: {error_name}: {error_msg}")
                raise

            if attempt == max_retries - 1:
                print(f"[{label}] All {max_retries} attempts failed: {error_name}: {error_msg}")
                raise

            wait_time = 2 ** attempt  # Exponential backoff: 1s, 2s, 4s
            print(f"[{label}] Retry {attempt + 1}/{max_retries} after {wait_time}s: {error_name}: {error_msg}")
            await asyncio.sleep(wait_time)


async def download_file(url: str, destination: Path) -> None:
    """Download a Telegram file to disk, retrying on timeouts."""
    async def fetch():
        async with httpx.AsyncClient(timeout=NETWORK_TIMEOUT, verify=DOWNLOAD_SSL_CONTEXT) as client:
            response = await client.get(url)
            response.raise_for_status()
            return response.content

    content = await with_retries(f"download {destination.name}", fetch)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with open(destination, "wb") as f:
        f.write(content)


async def safe_reply(message, text: str, entities=None, parse_mode=None, max_retries: int = MAX_RETRIES):
    """Reply to a message with retry logic for timeouts.

    Args:
        message: Telegram message object to reply to
        text: Text to send
        entities: Optional message entities (for collapsible blockquotes)
        parse_mode: Parse mode (Markdown, HTML, or None)
        max_retries: Maximum number of retry attempts

    Returns:
        The sent message, or None if all retries failed
    """
    if message is None:
        print(f"[safe_reply] Cannot reply: message is None")
        return None

    async def send():
        return await message.reply_text(text, entities=entities, parse_mode=parse_mode)

    try:
        return await with_retries("safe_reply", send, max_retries=max_retries)
    except Exception as e:
        # Last resort: a plain short message that is much more likely to go through
        fallback = f"Error: {type(e).__name__}" if is_non_retryable(e) else "Saved (reply failed)"
        try:
            return await message.reply_text(fallback, parse_mode=None)
        except Exception:
            return None


def create_collapsible_message(prefix: str, content: str, max_length: int = 1000) -> tuple[str, list]:
    """Create a message with collapsible blockquote for long content.

    Args:
        prefix: The visible prefix text (e.g., "Saved: file.ogg")
        content: The content to collapse (e.g., transcript or description)
        max_length: Maximum length of content to include (truncated if longer)

    Returns:
        (text, entities) tuple suitable for bot.send_message()
    """
    # Truncate content if needed
    if len(content) > max_length:
        content = content[:max_length] + "... (truncated)"

    # Build the full message
    full_text = f"{prefix}\n\n{content}"

    # Calculate offset for the collapsible part (after prefix and newlines)
    # The prefix ends with "\n\n" so offset is len(prefix) + 2
    offset = len(prefix) + 2

    # Create expandable blockquote entity for the content part
    entities = [
        MessageEntity(
            type=MessageEntityType.EXPANDABLE_BLOCKQUOTE,
            offset=offset,
            length=len(content)
        )
    ]

    return full_text, entities


def describe_image(image_path: Path) -> str:
    """Describe an image using Groq vision."""
    with open(image_path, "rb") as f:
        image_data = base64.b64encode(f.read()).decode("utf-8")

    prompt = textwrap.dedent("""\
        I'm building a personal knowledge base from screenshots and images sent to Telegram.
        Please analyze this image and provide:

        1. Type: screenshot, photo, terminal, code, diagram, document, etc.
        2. Main content: what is shown
        3. Visible text: any text you can read (put in a code block for readability)
        4. Potential use: what kind of article or note this might support

        Format clearly with sections. Put any OCR text in triple-backtick code blocks.
    """)

    completion_options = {
        "model": VISION_MODEL,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_data}"}},
                ],
            }
        ],
    }
    if VISION_MODEL == "qwen/qwen3.6-27b":
        completion_options["reasoning_effort"] = "none"

    response = groq_client.chat.completions.create(**completion_options)
    content = response.choices[0].message.content
    # Strip leading/trailing whitespace and clean up multiple blank lines
    lines = [line.rstrip() for line in content.strip().split('\n')]
    # Remove empty lines from start/end but keep structure
    while lines and not lines[0]:
        lines.pop(0)
    while lines and not lines[-1]:
        lines.pop()
    return '\n'.join(lines)


def get_timestamp(message_date: datetime) -> str:
    """Get timestamp from message for filenames."""
    return message_date.strftime("%Y%m%d_%H%M%S")


def get_filename(message_date: datetime, message_id: int, username: str = None) -> str:
    """Get unique filename using message_id to prevent collisions."""
    timestamp = message_date.strftime("%Y%m%d_%H%M%S")
    user_tag = username or "unknown"
    return f"{timestamp}_{user_tag}_msg{message_id}"


def is_allowed_chat(update: Update) -> bool:
    """Check if message is from the allowed chat."""
    return update.effective_chat.id == TELEGRAM_CHAT_ID


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /start command."""
    if not is_allowed_chat(update):
        return
    await update.message.reply_text(
        "Hello! I'm your writing assistant.\n\n"
        "Send me:\n"
        "• Text messages → saved as markdown\n"
        "• Voice messages → transcribed and saved\n"
        "• Photos → saved to assets/images\n"
        "• Videos → metadata saved with Telegram link\n"
        "• Files → saved, text files include content\n\n"
        "Use /process to analyze accumulated materials and update articles."
    )


async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /status command - show inbox count."""
    if not is_allowed_chat(update):
        return
    raw_files = list(INBOX_RAW.glob("*"))
    await update.message.reply_text(
        f"Inbox status:\n"
        f"📥 Raw items: {len([f for f in raw_files if not f.name.startswith('.')])}\n"
        f"📝 Articles: {len(list(ARTICLES_DIR.glob('*.md')))}"
    )


async def save_text_message(content: str, user_id: int, username: str = None, message_date: datetime = None, message_id: int = None) -> Path:
    """Save text message as markdown file."""
    msg_date = message_date or datetime.now()
    if message_id:
        base_name = get_filename(msg_date, message_id, username)
    else:
        base_name = f"{get_timestamp(msg_date)}_{username or f'user_{user_id}'}"
    filename = INBOX_RAW / f"{base_name}.md"
    filename.parent.mkdir(parents=True, exist_ok=True)

    # Build content without textwrap.dedent
    metadata = "\n".join([
        "---",
        "source: telegram",
        f"date: {msg_date.isoformat()}",
        f"user_id: {user_id}",
        f"username: {username or 'unknown'}",
        "---",
        "",
        ""
    ])

    with open(filename, "w", encoding="utf-8") as f:
        f.write(metadata + content)

    return filename


async def save_voice_message(file_path: str, user_id: int, username: str = None, message_date: datetime = None, message_id: int = None) -> tuple[Path, Path, str]:
    """Save voice message file and transcribe it."""
    msg_date = message_date or datetime.now()
    user_tag = username or f"user_{user_id}"

    if message_id:
        base_name = get_filename(msg_date, message_id, username)
    else:
        base_name = f"{get_timestamp(msg_date)}_{user_tag}"

    # Download and save the audio file
    audio_filename = INBOX_RAW / f"{base_name}.ogg"
    transcription_filename = INBOX_RAW / f"{base_name}_transcript.txt"

    # Download voice file
    await download_file(file_path, audio_filename)

    # Transcribe with Groq Whisper
    with open(audio_filename, "rb") as audio_file:
        transcription = groq_client.audio.transcriptions.create(
            file=audio_file,
            model="whisper-large-v3",
            response_format="text"
        )
        transcript_text = transcription.strip()

    # Build metadata without textwrap.dedent
    metadata = "\n".join([
        "---",
        "source: telegram_voice",
        f"date: {msg_date.isoformat()}",
        f"user_id: {user_id}",
        f"username: {username or 'unknown'}",
        f"audio_file: {audio_filename.name}",
        "---",
        "",
        ""
    ])
    # Wrap transcript text at 100 chars for readability
    wrapped_transcript = textwrap.fill(transcript_text, width=100)
    with open(transcription_filename, "w", encoding="utf-8") as f:
        f.write(metadata + wrapped_transcript)

    # Delete the .ogg file - we only need the transcript
    audio_filename.unlink()

    return audio_filename, transcription_filename, transcript_text


async def save_photo(file_path: str, user_id: int, username: str = None, caption: str = None, message_date: datetime = None, message_id: int = None) -> tuple[Path, str]:
    """Save photo to inbox/raw and return (filename, description)."""
    msg_date = message_date or datetime.now()
    user_tag = username or f"user_{user_id}"

    if message_id:
        base_name = get_filename(msg_date, message_id, username)
    else:
        base_name = f"{get_timestamp(msg_date)}_{user_tag}"

    # Save image in inbox/raw alongside its markdown description
    filename = INBOX_RAW / f"{base_name}.jpg"

    await download_file(file_path, filename)

    # Generate image description
    description = describe_image(filename)

    # Create markdown with description (image is in the same folder)
    md_filename = INBOX_RAW / f"{base_name}_photo.md"
    # Build content without textwrap.dedent to avoid indentation issues
    content_lines = [
        "---",
        f"source: telegram_photo",
        f"date: {msg_date.isoformat()}",
        f"user_id: {user_id}",
        f"username: {username or 'unknown'}",
        f"image_file: {filename.name}",
        "---",
        "",
        description,
    ]
    content = "\n".join(content_lines)
    if caption:
        content += f"\n\nCaption: {caption}"

    with open(md_filename, "w", encoding="utf-8") as f:
        f.write(content)

    return filename, description


async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle incoming text messages."""
    if not is_allowed_chat(update):
        return
    if update.message is None:
        print("[handle_text_message] Cannot process: update.message is None")
        return
    try:
        user = update.effective_user
        text = update.message.text
        msg_date = update.message.date
        msg_id = update.message.message_id

        filename = await save_text_message(text, user.id, user.username, msg_date, msg_id)
        await safe_reply(update.message, f"Saved as {filename.name}", parse_mode=None)
    except Exception as e:
        await safe_reply(update.message, f"Error: {type(e).__name__}: {e}", parse_mode=None)


async def handle_voice_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle incoming voice messages."""
    if not is_allowed_chat(update):
        return
    if update.message is None:
        print("[handle_voice_message] Cannot process: update.message is None")
        return
    try:
        user = update.effective_user
        voice = update.message.voice
        msg_date = update.message.date
        msg_id = update.message.message_id

        # Get the file path
        file = await with_retries("voice.get_file", voice.get_file)
        audio_file, transcript_file, transcript_text = await save_voice_message(file.file_path, user.id, user.username, msg_date, msg_id)

        # Send transcript to chat with collapsible blockquote
        prefix = f"Saved: {audio_file.name}"
        text, entities = create_collapsible_message(prefix, transcript_text, max_length=2000)
        await safe_reply(update.message, text, entities=entities)
    except Exception as e:
        await safe_reply(update.message, f"Error: {type(e).__name__}: {e}", parse_mode=None)


async def handle_audio_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle incoming audio messages (music/audio files sent with player UI).

    Telegram distinguishes between voice recordings (filters.VOICE) and audio files
    (filters.AUDIO). This handler catches the latter and transcribes them the same way.
    """
    if not is_allowed_chat(update):
        return
    if update.message is None:
        print("[handle_audio_message] Cannot process: update.message is None")
        return
    try:
        user = update.effective_user
        audio = update.message.audio
        msg_date = update.message.date
        msg_id = update.message.message_id

        # Get the file path
        file = await with_retries("audio.get_file", audio.get_file)
        audio_file, transcript_file, transcript_text = await save_voice_message(
            file.file_path, user.id, user.username, msg_date, msg_id
        )

        # Send transcript to chat with collapsible blockquote
        prefix = f"Saved: {audio.file_name or audio_file.name}"
        text, entities = create_collapsible_message(prefix, transcript_text, max_length=2000)
        await safe_reply(update.message, text, entities=entities)
    except Exception as e:
        await safe_reply(update.message, f"Error: {type(e).__name__}: {e}", parse_mode=None)


async def handle_photo_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle incoming photo messages."""
    if not is_allowed_chat(update):
        return
    # Skip edited messages - they have edited_message instead of message
    if update.message is None:
        if update.edited_message:
            print("[handle_photo_message] Skipping edited message")
        else:
            print("[handle_photo_message] Cannot process: update.message is None")
        return
    try:
        user = update.effective_user
        photo = update.message.photo[-1]  # Get largest photo
        caption = update.message.caption
        msg_date = update.message.date
        msg_id = update.message.message_id

        # Get the file path
        file = await with_retries("photo.get_file", photo.get_file)
        filename, description = await save_photo(file.file_path, user.id, user.username, caption, msg_date, msg_id)

        # Reply with description in collapsible blockquote
        prefix = f"Saved: {filename.name}"
        text, entities = create_collapsible_message(prefix, description, max_length=500)
        await safe_reply(update.message, text, entities=entities)
    except Exception as e:
        await safe_reply(update.message, f"Error: {type(e).__name__}: {e}", parse_mode=None)


async def handle_animation_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle incoming animation/GIF messages - saves metadata and Telegram link, does not download.

    Telegram auto-converts small soundless videos to animations (GIFs).
    We treat them the same as videos: save metadata only.
    """
    if not is_allowed_chat(update):
        return
    if update.message is None:
        print("[handle_animation_message] Cannot process: update.message is None")
        return
    try:
        user = update.effective_user
        animation = update.message.animation
        caption = update.message.caption
        text = update.message.text
        msg_date = update.message.date
        msg_id = update.message.message_id
        chat_id = update.effective_chat.id

        # Create base filename
        base_name = get_filename(msg_date, msg_id, user.username)
        md_filename = INBOX_RAW / f"{base_name}_video.md"

        # Build Telegram link to the message (group format)
        chat_id_str = str(chat_id).lstrip('-100')
        telegram_link = f"https://t.me/c/{chat_id_str}/{msg_id}"

        # Build video metadata
        metadata_lines = [
            "---",
            "source: telegram_video",
            f"date: {msg_date.isoformat()}",
            f"user_id: {user.id}",
            f"username: {user.username or 'unknown'}",
            f"message_id: {msg_id}",
            f"chat_id: {chat_id}",
        ]

        if animation:
            if animation.file_name:
                metadata_lines.append(f"file_name: {animation.file_name}")
            if animation.duration:
                metadata_lines.append(f"duration_seconds: {animation.duration}")
            if animation.width:
                metadata_lines.append(f"width: {animation.width}")
            if animation.height:
                metadata_lines.append(f"height: {animation.height}")
            if animation.file_size:
                metadata_lines.append(f"file_size_bytes: {animation.file_size}")

        metadata_lines.append("---")
        metadata_lines.append("")

        # Build content
        content_parts = metadata_lines.copy()
        content_parts.append(f"[View video on Telegram]({telegram_link})")
        content_parts.append("")

        # Add video info block
        video_info = []
        if animation:
            if animation.duration:
                minutes, seconds = divmod(animation.duration, 60)
                video_info.append(f"Duration: {minutes}m {seconds}s")
            if animation.width and animation.height:
                video_info.append(f"Resolution: {animation.width}x{animation.height}")
            if animation.file_size:
                size_mb = animation.file_size / (1024 * 1024)
                video_info.append(f"Size: {size_mb:.1f} MB")
            if animation.file_name:
                video_info.append(f"Filename: {animation.file_name}")

        if video_info:
            content_parts.append("Video info: " + ", ".join(video_info))
            content_parts.append("")

        if caption:
            content_parts.append(f"Caption: {caption}")
            content_parts.append("")

        if text:
            content_parts.append(f"Message text: {text}")
            content_parts.append("")

        # Write markdown file
        with open(md_filename, "w", encoding="utf-8") as f:
            f.write("\n".join(content_parts))

        reply_text = f"Saved video metadata: {md_filename.name}"
        await safe_reply(update.message, reply_text, parse_mode=None)
    except Exception as e:
        await safe_reply(update.message, f"Error: {type(e).__name__}: {e}", parse_mode=None)


async def handle_video_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle incoming video messages - saves metadata and Telegram link, does not download."""
    if not is_allowed_chat(update):
        return
    if update.message is None:
        print("[handle_video_message] Cannot process: update.message is None")
        return
    try:
        user = update.effective_user
        video = update.message.video
        caption = update.message.caption
        text = update.message.text
        msg_date = update.message.date
        msg_id = update.message.message_id
        chat_id = update.effective_chat.id

        # Create base filename
        base_name = get_filename(msg_date, msg_id, user.username)
        md_filename = INBOX_RAW / f"{base_name}_video.md"

        # Build Telegram link to the message (group format)
        # Format: https://t.me/c/{chat_id_without_minus}/{message_id}
        chat_id_str = str(chat_id).lstrip('-100')
        telegram_link = f"https://t.me/c/{chat_id_str}/{msg_id}"

        # Build video metadata
        metadata_lines = [
            "---",
            "source: telegram_video",
            f"date: {msg_date.isoformat()}",
            f"user_id: {user.id}",
            f"username: {user.username or 'unknown'}",
            f"message_id: {msg_id}",
            f"chat_id: {chat_id}",
        ]

        # Add video file info if available
        if video:
            if video.file_name:
                metadata_lines.append(f"file_name: {video.file_name}")
            if video.duration:
                metadata_lines.append(f"duration_seconds: {video.duration}")
            if video.width:
                metadata_lines.append(f"width: {video.width}")
            if video.height:
                metadata_lines.append(f"height: {video.height}")
            if video.file_size:
                metadata_lines.append(f"file_size_bytes: {video.file_size}")

        metadata_lines.append("---")
        metadata_lines.append("")

        # Build content
        content_parts = metadata_lines.copy()
        content_parts.append(f"[View video on Telegram]({telegram_link})")
        content_parts.append("")

        # Add video info block
        video_info = []
        if video:
            if video.duration:
                minutes, seconds = divmod(video.duration, 60)
                video_info.append(f"Duration: {minutes}m {seconds}s")
            if video.width and video.height:
                video_info.append(f"Resolution: {video.width}x{video.height}")
            if video.file_size:
                size_mb = video.file_size / (1024 * 1024)
                video_info.append(f"Size: {size_mb:.1f} MB")
            if video.file_name:
                video_info.append(f"Filename: {video.file_name}")

        if video_info:
            content_parts.append("Video info: " + ", ".join(video_info))
            content_parts.append("")

        # Add caption if present
        if caption:
            content_parts.append(f"Caption: {caption}")
            content_parts.append("")

        # Add text if present (separate from caption)
        if text:
            content_parts.append(f"Message text: {text}")
            content_parts.append("")

        # Write markdown file
        with open(md_filename, "w", encoding="utf-8") as f:
            f.write("\n".join(content_parts))

        # Reply with confirmation
        reply_text = f"Saved video metadata: {md_filename.name}"
        await safe_reply(update.message, reply_text, parse_mode=None)
    except Exception as e:
        await safe_reply(update.message, f"Error: {type(e).__name__}: {e}", parse_mode=None)


async def handle_document_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle incoming document/file messages."""
    if not is_allowed_chat(update):
        return
    if update.message is None:
        print("[handle_document_message] Cannot process: update.message is None")
        return
    try:
        user = update.effective_user
        document = update.message.document
        caption = update.message.caption
        msg_date = update.message.date
        msg_id = update.message.message_id

        # Get file info
        file_name = document.file_name
        extension = Path(file_name).suffix if Path(file_name).suffix else '.txt'

        # Video files: save metadata only, same as handle_video_message
        video_extensions = {'.mp4', '.mov', '.avi', '.mkv', '.webm'}
        if extension.lower() in video_extensions:
            chat_id = update.effective_chat.id
            base_name = get_filename(msg_date, msg_id, user.username)
            md_filename = INBOX_RAW / f"{base_name}_video.md"

            chat_id_str = str(chat_id).lstrip('-100')
            telegram_link = f"https://t.me/c/{chat_id_str}/{msg_id}"

            metadata_lines = [
                "---",
                "source: telegram_video",
                f"date: {msg_date.isoformat()}",
                f"user_id: {user.id}",
                f"username: {user.username or 'unknown'}",
                f"message_id: {msg_id}",
                f"chat_id: {chat_id}",
                f"file_name: {file_name}",
                "---",
                "",
            ]

            content_parts = metadata_lines.copy()
            content_parts.append(f"[View video on Telegram]({telegram_link})")
            content_parts.append("")

            if caption:
                content_parts.append(f"Caption: {caption}")
                content_parts.append("")

            with open(md_filename, "w", encoding="utf-8") as f:
                f.write("\n".join(content_parts))

            reply_text = f"Saved video metadata: {md_filename.name}"
            await safe_reply(update.message, reply_text, parse_mode=None)
            return

        file = await with_retries("document.get_file", document.get_file)
        file_path = file.file_path

        # Create base filename
        base_name = get_filename(msg_date, msg_id, user.username)
        saved_filename = INBOX_RAW / f"{base_name}{extension}"

        # Download the file
        await download_file(file_path, saved_filename)

        # Audio files: transcribe like voice messages
        audio_extensions = {'.m4a', '.mp3', '.wav', '.ogg', '.flac', '.webm'}
        if extension.lower() in audio_extensions:
            audio_file, transcript_file, transcript_text = await save_voice_message(
                file_path, user.id, user.username, msg_date, msg_id
            )
            # Delete the downloaded file since save_voice_message downloads its own copy
            if saved_filename.exists():
                saved_filename.unlink()
            prefix = f"Saved: {file_name}"
            text, entities = create_collapsible_message(prefix, transcript_text, max_length=2000)
            await safe_reply(update.message, text, entities=entities)
            return

        # For text files, read content and include in markdown
        text_content = None
        text_extensions = {'.txt', '.md', '.py', '.js', '.ts', '.json', '.yaml', '.yml', '.csv', '.log', '.sh', '.bash'}
        if extension.lower() in text_extensions:
            try:
                with open(saved_filename, "r", encoding="utf-8") as f:
                    text_content = f.read()
            except UnicodeDecodeError:
                # Binary file, skip text reading
                pass

        # Create markdown file with same format as text messages
        md_filename = INBOX_RAW / f"{base_name}.md"

        # Build frontmatter
        frontmatter = [
            "---",
            "source: telegram_file",
            f"date: {msg_date.isoformat()}",
            f"user_id: {user.id}",
            f"username: {user.username or 'unknown'}",
            f"original_filename: {file_name}",
            "---",
            "",
        ]

        # Add caption if present
        content_parts = []
        if caption:
            content_parts.append(caption)
            content_parts.append("")

        # Add file content if available
        if text_content is not None:
            content_parts.append(text_content)

        # Write markdown file
        with open(md_filename, "w", encoding="utf-8") as f:
            f.write("\n".join(frontmatter))
            if content_parts:
                f.write("\n".join(content_parts))

        # Reply with file info
        reply_text = f"Saved: {file_name}"
        if text_content:
            # Include content preview in collapsible blockquote
            preview = text_content[:500] + "..." if len(text_content) > 500 else text_content
            text, entities = create_collapsible_message(reply_text, preview, max_length=500)
            await safe_reply(update.message, text, entities=entities)
        else:
            await safe_reply(update.message, reply_text, parse_mode=None)
    except Exception as e:
        await safe_reply(update.message, f"Error: {type(e).__name__}: {e}", parse_mode=None)


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Log errors and send details to chat."""
    error = context.error

    # Send error details to chat
    error_msg = f"Error: {type(error).__name__}: {error}"
    if update and update.effective_message:
        await update.effective_message.reply_text(error_msg)

    # Also print to console
    print(f"Error: {error}")
    traceback.print_exc()


def _without_credentials(text: str) -> str:
    """Drop the user:password part of URLs so git output can be logged."""
    return re.sub(r"://[^/\s@]+@", "://", text)


def _git(repo_path: Path, *args: str) -> subprocess.CompletedProcess:
    """Run a git command; failures reach the log without URL credentials."""
    try:
        result = subprocess.run(
            ["git", *args], cwd=repo_path,
            capture_output=True, text=True, errors="replace", timeout=60,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise RuntimeError(
            f"Git {args[0]} did not finish ({type(error).__name__}). "
            "Local notes and commits are preserved."
        ) from error
    if result.returncode:
        print(f"[git] git {' '.join(args)} exited {result.returncode}: "
              f"{_without_credentials(result.stderr)[-500:]}", flush=True)
    return result


def _failure_reason(stderr: str) -> str:
    """Classify git's error output into a fixed phrase that is safe for chat."""
    text = stderr.lower()
    for fragments, reason in (
        (("unstaged changes", "uncommitted changes", "unmerged"), "uncommitted changes to tracked files"),
        (("would be overwritten",), "files in the way of the remote changes"),
        (("could not read from remote", "permission denied", "authentication failed", "host key verification"),
         "GitHub rejected the server's credentials"),
        (("could not resolve host", "unable to access", "timed out", "connection refused", "network is unreachable"),
         "GitHub is unreachable from the server"),
        (("non-fast-forward", "fetch first"), "the remote moved ahead during the push"),
    ):
        if any(fragment in text for fragment in fragments):
            return reason
    return ""


def _unfinished_git_operation(repo_path: Path) -> str | None:
    """Name the rebase, merge, cherry-pick or revert an earlier run left open."""
    git_dir = _git(repo_path, "rev-parse", "--git-dir")
    if git_dir.returncode:
        return None
    root = repo_path / git_dir.stdout.strip()
    for markers, operation in (
        (("rebase-merge", "rebase-apply"), "rebase"),
        (("MERGE_HEAD",), "merge"),
        (("CHERRY_PICK_HEAD",), "cherry-pick"),
        (("REVERT_HEAD",), "revert"),
    ):
        if any((root / marker).exists() for marker in markers):
            return operation
    return None


def _unmerged_files(repo_path: Path) -> list[str]:
    """Files with unresolved conflict entries in the index."""
    result = _git(repo_path, "ls-files", "--unmerged")
    return sorted({line.split("\t", 1)[1] for line in result.stdout.splitlines() if "\t" in line})


def _list_files(files: list[str]) -> str:
    return ", ".join(files[:10]) + (f" and {len(files) - 10} more" if len(files) > 10 else "")


def _integrate_remote_changes(repo_path: Path) -> str | None:
    """Put local commits on top of the remote branch; warn when edits had to be parked."""
    operation = _unfinished_git_operation(repo_path)
    if operation:
        raise RuntimeError(
            f"A git {operation} from an earlier run is unfinished, so nothing was pushed. "
            f"Local notes and commits are preserved; finish it with git {operation} --continue "
            f"or undo it with git {operation} --abort on the server."
        )
    unmerged = _unmerged_files(repo_path)
    if unmerged:
        raise RuntimeError(
            f"Unresolved merge conflicts ({_list_files(unmerged)}) block the push. "
            "Local notes and commits are preserved; resolve them on the server."
        )

    if _git(repo_path, "fetch", "origin").returncode:
        # An unreachable remote is reported by the push attempt.
        return None
    # git prints "ahead<TAB>behind" for HEAD...@{upstream}.
    counts = _git(repo_path, "rev-list", "--left-right", "--count", "HEAD...@{upstream}")
    try:
        behind = int(counts.stdout.split()[1])
    except (IndexError, ValueError):
        # Without a configured upstream, let git pull decide.
        behind = 1
    if behind == 0:
        # Nothing to rebase, so uncommitted edits are none of git's business.
        return None

    # The server keeps uncommitted edits in its working tree. Without
    # --autostash git refuses the pull outright, leaving every push unattempted.
    tracked_changes = _git(repo_path, "status", "--porcelain", "--untracked-files=no").stdout.strip()
    pull = _git(repo_path, *(["pull", "--rebase"] + (["--autostash"] if tracked_changes else [])))
    if pull.returncode:
        if _unfinished_git_operation(repo_path) == "rebase":
            # Local and remote commits overlap: put everything back before reporting.
            conflicting = _unmerged_files(repo_path)
            _git(repo_path, "rebase", "--abort")
            if conflicting:
                raise RuntimeError(
                    f"Local and remote commits change the same files ({_list_files(conflicting)}), "
                    "so the rebase was undone and nothing was pushed. "
                    "Local notes and commits are preserved."
                )
        reason = _failure_reason(pull.stderr) or f"git exit code {pull.returncode}"
        raise RuntimeError(
            f"Git pull --rebase failed ({reason}). Local notes and commits are preserved; "
            "resolve the repository state before retrying."
        )

    # The rebase went through and git re-applied the parked edits itself. When
    # that clashes, git keeps them in the stash; conflict markers must not stay
    # in a live bot directory, so tracked files go back to the new commit.
    conflicted = _unmerged_files(repo_path)
    if not conflicted:
        return None
    _git(repo_path, "reset", "--hard")
    stash = _git(repo_path, "stash", "list", "-1", "--format=%gd").stdout.strip() or "the stash list"
    print(f"[git] Uncommitted edits conflict with pulled changes ({_list_files(conflicted)}); "
          f"left in {stash}", flush=True)
    return (
        f"Warning: uncommitted server edits to {len(conflicted)} file(s) ({_list_files(conflicted)}) "
        f"conflict with the pulled changes. They are parked in {stash}; run git stash pop on the "
        "server and resolve them. Until then these files match the last commit."
    )


def push_processed_changes(repo_path: Path) -> str | None:
    """Rebase before each push; leave local notes intact on any failure.

    Returns a warning for the chat when uncommitted edits had to be parked.
    """
    warning = None
    for attempt in range(2):
        warning = _integrate_remote_changes(repo_path) or warning
        push = _git(repo_path, "push")
        if push.returncode == 0:
            return warning
    reason = _failure_reason(push.stderr) or f"git exit code {push.returncode}"
    raise RuntimeError(
        f"Git push failed after retry ({reason}). Local notes and commits are preserved."
    )


def fit_summary(summary: str, warning: str | None) -> str:
    """Keep the final chat message under Telegram's limit when a warning is added."""
    marker = "\n... (truncated)"
    room = 3800 - len(f"\n{warning}\n" if warning else "") - len(marker)
    return summary if len(summary) <= room else summary[:room] + marker


async def process_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /process command - analyze inbox and update articles."""
    if not is_allowed_chat(update):
        return

    bot = context.bot
    chat_id = update.effective_chat.id

    await update.message.reply_text("Processing inbox with Claude... This may take a few minutes.")

    # Start timing
    start_time = time.time()

    # Create and start the message queue (for regular messages)
    queue = MessageQueue(chat_id, bot, send_interval=20.0)
    await queue.start()

    # Create and start the progress tracker (for editable progress display)
    progress = ProgressTracker(bot, chat_id)
    await progress.start()

    # Use SessionRetrier to handle Claude execution with auto-retry
    session_retrier = SessionRetrier(REPO_PATH, LOGS_DIR)

    # Progress callback - sends to progress tracker
    def on_progress(msg: str):
        progress.add_message(msg)

    try:
        # Run Claude with automatic retry on failure
        success, commit_hash, error_msg = await session_retrier.run_with_auto_retry(
            chat_id=chat_id,
            bot=bot,
            on_progress=on_progress
        )

        if not success:
            await queue.stop()
            await bot.send_message(chat_id=chat_id, text=error_msg, parse_mode=None)
            return

        warning = None
        if commit_hash:
            print("[process_command] Rebasing and pushing processed changes...", flush=True)
            warning = await asyncio.to_thread(push_processed_changes, REPO_PATH)
            # Rebasing can change the commit ID used in the Telegram link.
            commit_hash = session_retrier.get_commit_hash()

        # Get remote URL to construct GitHub link
        print(f"[process_command] Getting remote URL...", flush=True)
        remote_result = subprocess.run(
            ["git", "config", "--get", "remote.origin.url"],
            cwd=REPO_PATH,
            capture_output=True,
            text=True,
            timeout=5
        )
        remote_url = remote_result.stdout.strip()

        # Convert git@github.com:user/repo.git to https://github.com/user/repo
        if commit_hash is None:
            github_url = None
        elif remote_url.startswith("git@github.com:"):
            repo_url = remote_url[15:].removesuffix(".git")
            github_url = f"https://github.com/{repo_url}/commit/{commit_hash}"
        elif remote_url.startswith("https://github.com/"):
            repo_url = remote_url[19:].removesuffix(".git")
            github_url = f"https://github.com/{repo_url}/commit/{commit_hash}"
        else:
            github_url = None

        # Stop queue and wait for all progress messages to be sent
        await queue.stop()
        print(f"[process_command] Queue stopped, now sending summary...", flush=True)

        # Calculate duration
        duration = time.time() - start_time
        duration_str = f"{int(duration // 60)}m {int(duration % 60)}s"

        msg = f"Processing complete! Duration: {duration_str}\n\n"
        if github_url:
            msg += f"Commit: {github_url}\n"
        elif commit_hash:
            msg += f"Commit: `{commit_hash[:8]}`\n"
        else:
            msg += "No commit made (nothing to process).\n"
        if warning:
            msg += f"\n{warning}\n"

        # Add summary content
        summaries_dir = REPO_PATH / "inbox" / "summaries"
        print(f"[process_command] Checking summaries dir: {summaries_dir}", flush=True)
        summaries = sorted(summaries_dir.glob("summary_*.md"), key=lambda x: x.stat().st_mtime, reverse=True)
        print(f"[process_command] Found {len(summaries)} summary files", flush=True)
        if summaries:
            latest_summary = summaries[0]
            print(f"[process_command] Reading summary: {latest_summary.name}", flush=True)
            with open(latest_summary, "r", encoding="utf-8") as f:
                summary_content = f.read()
            msg += f"\nSummary:\n\n{fit_summary(summary_content, warning)}"

        print(f"[process_command] Sending summary message ({len(msg)} chars)", flush=True)
        # Send summary as direct message (not through queue)
        await bot.send_message(chat_id=chat_id, text=msg, parse_mode=None)
        print(f"[process_command] Summary sent successfully", flush=True)

    except Exception as e:
        print(f"[process_command] Error: {type(e).__name__}: {e}")
        await queue.stop()
        # Try to send error message
        try:
            await bot.send_message(chat_id=chat_id, text=f"Error: {type(e).__name__}: {e}", parse_mode=None)
        except:
            pass


def main() -> None:
    """Start the bot."""
    if not TELEGRAM_BOT_API_KEY:
        print("Error: TELEGRAM_BOT_API_KEY not found in .env")
        return

    # Create the Application
    application = (
        Application.builder()
        .token(TELEGRAM_BOT_API_KEY)
        .connect_timeout(NETWORK_TIMEOUT)
        .read_timeout(NETWORK_TIMEOUT)
        .write_timeout(NETWORK_TIMEOUT)
        .build()
    )

    # Register command handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("status", status_command))
    application.add_handler(CommandHandler("process", process_command))

    # Register message handlers
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message))
    application.add_handler(MessageHandler(filters.VOICE, handle_voice_message))
    application.add_handler(MessageHandler(filters.AUDIO, handle_audio_message))
    application.add_handler(MessageHandler(filters.PHOTO, handle_photo_message))
    application.add_handler(MessageHandler(filters.VIDEO, handle_video_message))
    application.add_handler(MessageHandler(filters.ANIMATION, handle_animation_message))
    application.add_handler(MessageHandler(filters.Document.ALL, handle_document_message))

    # Register error handler
    application.add_error_handler(error_handler)

    # Start the bot (run_polling creates its own event loop)
    # Only listen for message updates, not reactions or other update types
    print(f"Bot running...")
    application.run_polling(allowed_updates=[Update.MESSAGE])


if __name__ == "__main__":
    main()
