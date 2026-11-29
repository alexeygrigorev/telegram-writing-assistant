"""Unit tests for main.py with mocks."""

import base64
import subprocess
from datetime import datetime
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, Mock, patch

import pytest
from telegram import Update, User, Chat

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from main import get_timestamp, is_allowed_chat


class TestGetTimestamp:
    """Tests for get_timestamp function."""

    def test_timestamp_format(self):
        """Test that timestamp returns correct format."""
        dt = datetime(2026, 1, 17, 7, 48, 38)
        result = get_timestamp(dt)
        assert result == "20260117_074838"

    def test_timestamp_with_different_time(self):
        """Test timestamp with different time."""
        dt = datetime(2025, 12, 31, 23, 59, 59)
        result = get_timestamp(dt)
        assert result == "20251231_235959"


class TestIsAllowedChat:
    """Tests for is_allowed_chat function."""

    @patch("main.TELEGRAM_CHAT_ID", 123456)
    def test_allowed_chat(self):
        """Test that correct chat is allowed."""
        update = Mock(spec=Update)
        update.effective_chat.id = 123456
        assert is_allowed_chat(update) is True

    @patch("main.TELEGRAM_CHAT_ID", 123456)
    def test_different_chat_not_allowed(self):
        """Test that different chat is not allowed."""
        update = Mock(spec=Update)
        update.effective_chat.id = 999999
        assert is_allowed_chat(update) is False


class TestCreateCollapsibleMessage:
    """Tests for create_collapsible_message function."""

    def test_create_collapsible_message_basic(self):
        """Test basic collapsible message creation."""
        from main import create_collapsible_message
        from telegram.constants import MessageEntityType

        prefix = "Saved: audio.ogg"
        content = "This is a transcript."
        text, entities = create_collapsible_message(prefix, content)

        # Check text structure
        assert text == "Saved: audio.ogg\n\nThis is a transcript."

        # Check entities
        assert len(entities) == 1
        entity = entities[0]
        assert entity.type == MessageEntityType.EXPANDABLE_BLOCKQUOTE
        # Offset should be after prefix and newlines (len(prefix) + 2)
        assert entity.offset == len(prefix) + 2
        assert entity.length == len(content)

    def test_create_collapsible_message_with_long_content(self):
        """Test that long content is truncated."""
        from main import create_collapsible_message
        from telegram.constants import MessageEntityType

        prefix = "Saved: audio.ogg"
        content = "x" * 1500  # Longer than default max_length
        text, entities = create_collapsible_message(prefix, content, max_length=1000)

        # Content should be truncated
        assert "... (truncated)" in text
        assert len(entities) == 1
        # The entity should cover the truncated content
        entity = entities[0]
        assert entity.type == MessageEntityType.EXPANDABLE_BLOCKQUOTE

    def test_create_collapsible_message_with_unicode(self):
        """Test collapsible message with Unicode characters."""
        from main import create_collapsible_message
        from telegram.constants import MessageEntityType

        prefix = "Saved: аудио.ogg"
        content = "Это транскрипция на русском языке"
        text, entities = create_collapsible_message(prefix, content)

        assert "аудио.ogg" in text
        assert len(entities) == 1
        assert entities[0].type == MessageEntityType.EXPANDABLE_BLOCKQUOTE

    def test_create_collapsible_message_empty_content(self):
        """Test collapsible message with empty content."""
        from main import create_collapsible_message
        from telegram.constants import MessageEntityType

        prefix = "Saved: audio.ogg"
        content = ""
        text, entities = create_collapsible_message(prefix, content)

        assert text == "Saved: audio.ogg\n\n"
        assert len(entities) == 1
        # Entity with zero length for empty content
        assert entities[0].length == 0

    def test_create_collapsible_message_multiline_content(self):
        """Test collapsible message with multiline content."""
        from main import create_collapsible_message
        from telegram.constants import MessageEntityType

        prefix = "Saved: audio.ogg"
        content = "Line 1\nLine 2\nLine 3"
        text, entities = create_collapsible_message(prefix, content)

        assert "Line 1" in text
        assert "Line 2" in text
        assert "Line 3" in text
        assert len(entities) == 1
        entity = entities[0]
        assert entity.type == MessageEntityType.EXPANDABLE_BLOCKQUOTE
        # Offset should be after prefix and newlines
        assert entity.offset == len(prefix) + 2


class TestDescribeImage:
    """Tests for describe_image function."""

    @patch("main.groq_client")
    def test_describe_image_success(self, mock_groq):
        """Test successful image description."""
        # Import here to avoid early import issues
        from main import describe_image

        # Create a temporary test image
        test_image = Path(__file__).parent.parent / "test_image.jpg"
        test_image_bytes = b"fake_image_data"
        test_image.write_bytes(test_image_bytes)

        try:
            # Mock Groq response
            mock_response = MagicMock()
            mock_response.choices = [MagicMock()]
            mock_response.choices[0].message.content = "Type: screenshot. Content: A test image."
            mock_groq.chat.completions.create.return_value = mock_response

            result = describe_image(test_image)
            assert result == "Type: screenshot. Content: A test image."

            # Verify Groq was called correctly
            mock_groq.chat.completions.create.assert_called_once()
            call_args = mock_groq.chat.completions.create.call_args
            assert call_args[1]["model"] == "qwen/qwen3.6-27b"
            assert call_args[1]["reasoning_effort"] == "none"
        finally:
            # Cleanup
            if test_image.exists():
                test_image.unlink()

    @patch("main.groq_client")
    def test_describe_image_cleans_whitespace(self, mock_groq):
        """Test that extra whitespace is cleaned from response."""
        from main import describe_image

        test_image = Path(__file__).parent.parent / "test_image_whitespace.jpg"
        test_image.write_bytes(b"fake_image_data")

        try:
            # Mock Groq response with extra whitespace - removes leading/trailing blank lines
            mock_response = MagicMock()
            mock_response.choices = [MagicMock()]
            mock_response.choices[0].message.content = "\n\n\n  Type: screenshot.  \n  Content: Test.  \n\n\n"
            mock_groq.chat.completions.create.return_value = mock_response

            result = describe_image(test_image)
            # Leading/trailing blank lines removed, trailing spaces on each line removed
            assert result == "Type: screenshot.\n  Content: Test."
        finally:
            if test_image.exists():
                test_image.unlink()


class TestClaudeRunner:
    """Tests for ClaudeRunner class."""

    def test_claude_event_properties(self):
        """Test ClaudeEvent property detection."""
        from claude_runner import ClaudeEvent

        # Test system init event
        event = ClaudeEvent({"type": "system", "subtype": "init", "model": "claude-4"})
        assert event.is_system_init is True
        assert event.is_assistant is False
        assert event.is_user is False

        # Test assistant event
        event = ClaudeEvent({"type": "assistant", "message": {"content": []}})
        assert event.is_system_init is False
        assert event.is_assistant is True
        assert event.is_user is False

        # Test user event
        event = ClaudeEvent({"type": "user", "tool_use_result": {}})
        assert event.is_system_init is False
        assert event.is_assistant is False
        assert event.is_user is True

    def test_claude_event_get_message(self):
        """Test ClaudeEvent.get_message method."""
        from claude_runner import ClaudeEvent

        event = ClaudeEvent({
            "type": "assistant",
            "message": {"role": "assistant", "content": "test"}
        })
        assert event.get_message() == {"role": "assistant", "content": "test"}

    def test_claude_event_get_tool_use_result(self):
        """Test ClaudeEvent.get_tool_use_result method."""
        from claude_runner import ClaudeEvent

        event = ClaudeEvent({
            "type": "user",
            "tool_use_result": {"type": "text", "content": "result"}
        })
        assert event.get_tool_use_result() == {"type": "text", "content": "result"}

    def test_format_tool_use_read(self):
        """Test formatting Read tool use - returns None to avoid noise."""
        from claude_runner import ClaudeProgressFormatter

        result = ClaudeProgressFormatter.format_tool_use("Read", {"file_path": "/path/to/file.py"})
        assert result is None  # Skip "Reading..." messages, only show when done

    def test_format_tool_use_write(self):
        """Test formatting Write tool use."""
        from claude_runner import ClaudeProgressFormatter

        result = ClaudeProgressFormatter.format_tool_use("Write", {"file_path": "/path/to/file.py"})
        assert result == "✍️  Writing: `file.py`"

    def test_format_tool_use_edit(self):
        """Test formatting Edit tool use."""
        from claude_runner import ClaudeProgressFormatter

        result = ClaudeProgressFormatter.format_tool_use("Edit", {"file_path": "/path/to/file.py"})
        assert result == "✏️  Editing: `file.py`"

    def test_format_tool_use_bash(self):
        """Test formatting Bash tool use."""
        from claude_runner import ClaudeProgressFormatter

        result = ClaudeProgressFormatter.format_tool_use("Bash", {"command": "git status"})
        assert result == "💻 Running: `git status...`"

    def test_format_tool_use_todowrite_with_in_progress(self):
        """Test formatting TodoWrite shows current task progress."""
        from claude_runner import ClaudeProgressFormatter

        todos = [
            {"status": "completed", "content": "Task 1"},
            {"status": "in_progress", "content": "Process text content"},
            {"status": "pending", "content": "Task 3"},
        ]
        result = ClaudeProgressFormatter.format_tool_use("TodoWrite", {"todos": todos})
        assert result == "📋 Tasks [1/3]: Process text content"

    def test_format_tool_use_todowrite_all_completed(self):
        """Test formatting TodoWrite when all tasks are done."""
        from claude_runner import ClaudeProgressFormatter

        todos = [
            {"status": "completed", "content": "Task 1"},
            {"status": "completed", "content": "Task 2"},
        ]
        result = ClaudeProgressFormatter.format_tool_use("TodoWrite", {"todos": todos})
        assert result == "📋 Tasks [2/2]"

    def test_format_tool_use_todowrite_empty(self):
        """Test formatting TodoWrite with empty todos returns None."""
        from claude_runner import ClaudeProgressFormatter

        result = ClaudeProgressFormatter.format_tool_use("TodoWrite", {"todos": []})
        assert result is None

    def test_format_tool_use_task(self):
        """Test formatting Task (subagent) tool use."""
        from claude_runner import ClaudeProgressFormatter

        result = ClaudeProgressFormatter.format_tool_use("Task", {
            "description": "Research claude-pilot repo",
            "subagent_type": "general-purpose",
            "prompt": "Fetch the content..."
        })
        assert result == "🤖 Agent: Research claude-pilot repo"

    def test_format_tool_use_task_background(self):
        """Test formatting background Task shows (bg) suffix."""
        from claude_runner import ClaudeProgressFormatter

        result = ClaudeProgressFormatter.format_tool_use("Task", {
            "description": "Summarize article",
            "subagent_type": "general-purpose",
            "run_in_background": True,
            "prompt": "..."
        })
        assert result == "🤖 Agent (bg): Summarize article"

    def test_format_tool_use_agent(self):
        """Test formatting Agent tool use (new tool name for subagents)."""
        from claude_runner import ClaudeProgressFormatter

        result = ClaudeProgressFormatter.format_tool_use("Agent", {
            "description": "Resource-describer: Scrapling",
            "subagent_type": "general-purpose",
            "run_in_background": True,
            "prompt": "..."
        })
        assert result == "🤖 Agent (bg): Resource-describer: Scrapling"

    def test_format_tool_use_task_no_description(self):
        """Test formatting Task with no description returns None."""
        from claude_runner import ClaudeProgressFormatter

        result = ClaudeProgressFormatter.format_tool_use("Task", {
            "subagent_type": "general-purpose",
            "prompt": "..."
        })
        assert result is None

    def test_format_tool_use_glob(self):
        """Test formatting Glob tool use."""
        from claude_runner import ClaudeProgressFormatter

        result = ClaudeProgressFormatter.format_tool_use("Glob", {"pattern": "**/*.py"})
        assert result == "🔍 Finding: **/*.py"

    def test_format_tool_use_grep(self):
        """Test formatting Grep tool use."""
        from claude_runner import ClaudeProgressFormatter

        result = ClaudeProgressFormatter.format_tool_use("Grep", {"pattern": "import", "path": "."})
        assert result == "🔎 Searching: `import` in `.`"

    def test_format_tool_use_unknown(self):
        """Test formatting unknown tool use returns None."""
        from claude_runner import ClaudeProgressFormatter

        result = ClaudeProgressFormatter.format_tool_use("UnknownTool", {})
        assert result is None

    def test_format_tool_result_with_file(self):
        """Test formatting tool result with file info."""
        from claude_runner import ClaudeProgressFormatter

        result = ClaudeProgressFormatter.format_tool_result({
            "type": "text",
            "file": {"filePath": "/path/to/file.py", "numLines": 100}
        })
        assert result == "📖 Read: `file.py` (100 lines)"

    def test_format_tool_result_with_filenames(self):
        """Test formatting tool result with filenames."""
        from claude_runner import ClaudeProgressFormatter

        result = ClaudeProgressFormatter.format_tool_result({
            "filenames": ["file1.py", "file2.py"],
            "numFiles": 2
        })
        assert result == "🔍 Found: 2 files"

    def test_format_tool_result_with_duration(self):
        """Test formatting tool result with duration."""
        from claude_runner import ClaudeProgressFormatter

        result = ClaudeProgressFormatter.format_tool_result({"durationMs": 1234})
        assert result == "✅ Done in 1234ms"

    def test_format_tool_result_unknown(self):
        """Test formatting unknown tool result returns None."""
        from claude_runner import ClaudeProgressFormatter

        result = ClaudeProgressFormatter.format_tool_result({"unknown": "value"})
        assert result is None

    def test_format_assistant_text(self):
        """Test formatting assistant text."""
        from claude_runner import ClaudeProgressFormatter

        text = "This is a long message that should be truncated because it exceeds two hundred characters in length. " * 3
        result = ClaudeProgressFormatter.format_assistant_text(text)
        assert result.startswith("💬")
        assert "..." in result
        assert len(result) < 250  # Should be truncated


class TestHandleVideoMessage:
    """Tests for handle_video_message function."""

    @patch("main.TELEGRAM_CHAT_ID", -1001234567890)
    @pytest.mark.asyncio
    async def test_handle_video_basic(self, tmp_path):
        """Test basic video message handling creates markdown file with metadata."""
        from main import handle_video_message

        # Create update with video
        update = Mock(spec=Update)
        update.effective_chat.id = -1001234567890
        update.effective_user.id = 12345
        update.effective_user.username = "testuser"
        update.message.message_id = 100
        update.message.date = datetime(2026, 2, 7, 12, 0, 0)

        # Mock video object
        video = MagicMock()
        video.duration = 90
        video.width = 1920
        video.height = 1080
        video.file_size = 5242880
        video.file_name = "demo.mp4"
        update.message.video = video
        update.message.caption = "Screen recording of feature"
        update.message.text = None

        # Mock reply
        update.message.reply_text = AsyncMock(return_value=MagicMock())

        # Write into a real directory. Patching INBOX_RAW with a MagicMock would
        # make the handler's open() receive a mock, and open() treats any object
        # with __index__ as a file descriptor - MagicMock.__index__ returns 1,
        # so the handler would silently close stdout.
        with patch("main.INBOX_RAW", tmp_path):
            await handle_video_message(update, MagicMock())

        # Verify reply was sent
        update.message.reply_text.assert_called_once()

        # Verify the markdown file was written with the video metadata
        written = list(tmp_path.glob("*_video.md"))
        assert len(written) == 1
        content = written[0].read_text(encoding="utf-8")
        assert "source: telegram_video" in content
        assert "file_name: demo.mp4" in content
        assert "duration_seconds: 90" in content
        assert "width: 1920" in content
        assert "height: 1080" in content
        assert "file_size_bytes: 5242880" in content
        assert "Duration: 1m 30s" in content
        assert "Resolution: 1920x1080" in content
        assert "Size: 5.0 MB" in content
        assert "Caption: Screen recording of feature" in content

    @patch("main.INBOX_RAW")
    @patch("main.TELEGRAM_CHAT_ID", -1003688590333)
    @pytest.mark.asyncio
    async def test_video_telegram_link_group_format(self, mock_inbox_raw):
        """Test that Telegram link uses correct group format."""
        from main import handle_video_message

        mock_inbox_path = MagicMock()
        mock_inbox_raw.__truediv__ = MagicMock(return_value=mock_inbox_path)
        mock_file = MagicMock()
        mock_inbox_path.__truediv__.return_value = mock_file

        # Track what was written
        written_content = []
        def mock_write(content):
            written_content.append(content)

        mock_open = MagicMock()
        mock_open.return_value.__enter__ = MagicMock(return_value=MagicMock(write=mock_write))
        mock_open.return_value.__exit__ = MagicMock(return_value=False)

        update = Mock(spec=Update)
        update.effective_chat.id = -1003688590333
        update.effective_user.id = 12345
        update.effective_user.username = "testuser"
        update.message.message_id = 1077
        update.message.date = datetime(2026, 2, 7, 12, 0, 0)

        video = MagicMock()
        video.duration = 45
        video.width = 1920
        video.height = 1080
        video.file_size = 3145728
        video.file_name = None
        update.message.video = video
        update.message.caption = None
        update.message.text = None

        update.message.reply_text = AsyncMock()

        with patch("builtins.open", mock_open):
            await handle_video_message(update, MagicMock())

        # Verify the content contains the correct Telegram link
        # For chat_id -1003688590333, link should be https://t.me/c/3688590333/1077
        content = written_content[0] if written_content else ""
        assert "https://t.me/c/3688590333/1077" in content

    @patch("main.INBOX_RAW")
    @patch("main.TELEGRAM_CHAT_ID", -1001234567890)
    @pytest.mark.asyncio
    async def test_video_with_caption(self, mock_inbox_raw):
        """Test video with caption includes caption in output."""
        from main import handle_video_message

        mock_inbox_path = MagicMock()
        mock_inbox_raw.__truediv__ = MagicMock(return_value=mock_inbox_path)
        mock_file = MagicMock()
        mock_inbox_path.__truediv__.return_value = mock_file

        written_content = []
        def mock_write(content):
            written_content.append(content)

        mock_open = MagicMock()
        mock_open.return_value.__enter__ = MagicMock(return_value=MagicMock(write=mock_write))
        mock_open.return_value.__exit__ = MagicMock(return_value=False)

        update = Mock(spec=Update)
        update.effective_chat.id = -1001234567890
        update.effective_user.id = 12345
        update.effective_user.username = "testuser"
        update.message.message_id = 100
        update.message.date = datetime(2026, 2, 7, 12, 0, 0)

        video = MagicMock()
        video.duration = 120
        video.width = None
        video.height = None
        video.file_size = 10485760
        video.file_name = "recording.mov"
        update.message.video = video
        update.message.caption = "This is a screen recording"
        update.message.text = None

        update.message.reply_text = AsyncMock()

        with patch("builtins.open", mock_open):
            await handle_video_message(update, MagicMock())

        content = written_content[0] if written_content else ""
        assert "Caption: This is a screen recording" in content

    @patch("main.INBOX_RAW")
    @patch("main.TELEGRAM_CHAT_ID", -1001234567890)
    @pytest.mark.asyncio
    async def test_video_with_message_text(self, mock_inbox_raw):
        """Test video with separate message text includes text in output."""
        from main import handle_video_message

        mock_inbox_path = MagicMock()
        mock_inbox_raw.__truediv__ = MagicMock(return_value=mock_inbox_path)
        mock_file = MagicMock()
        mock_inbox_path.__truediv__.return_value = mock_file

        written_content = []
        def mock_write(content):
            written_content.append(content)

        mock_open = MagicMock()
        mock_open.return_value.__enter__ = MagicMock(return_value=MagicMock(write=mock_write))
        mock_open.return_value.__exit__ = MagicMock(return_value=False)

        update = Mock(spec=Update)
        update.effective_chat.id = -1001234567890
        update.effective_user.id = 12345
        update.effective_user.username = "testuser"
        update.message.message_id = 100
        update.message.date = datetime(2026, 2, 7, 12, 0, 0)

        video = MagicMock()
        video.duration = 30
        video.width = 1280
        video.height = 720
        video.file_size = 2097152
        video.file_name = None
        update.message.video = video
        update.message.caption = None
        update.message.text = "Check this out"

        update.message.reply_text = AsyncMock()

        with patch("builtins.open", mock_open):
            await handle_video_message(update, MagicMock())

        content = written_content[0] if written_content else ""
        assert "Message text: Check this out" in content

    @patch("main.INBOX_RAW")
    @patch("main.TELEGRAM_CHAT_ID", -1001234567890)
    @pytest.mark.asyncio
    async def test_video_rejects_wrong_chat(self, mock_inbox_raw):
        """Test that video from wrong chat is rejected."""
        from main import handle_video_message

        update = Mock(spec=Update)
        update.effective_chat.id = -9999999999  # Wrong chat
        update.effective_user.id = 12345
        update.effective_user.username = "testuser"
        update.message.message_id = 100
        update.message.date = datetime(2026, 2, 7, 12, 0, 0)

        video = MagicMock()
        update.message.video = video
        update.message.caption = None
        update.message.text = None

        update.message.reply_text = AsyncMock()

        await handle_video_message(update, MagicMock())

        # Should not reply for wrong chat
        update.message.reply_text.assert_not_called()

    @patch("main.INBOX_RAW")
    @patch("main.TELEGRAM_CHAT_ID", -1001234567890)
    @pytest.mark.asyncio
    async def test_video_with_all_metadata(self, mock_inbox_raw):
        """Test video with all metadata fields populated."""
        from main import handle_video_message

        mock_inbox_path = MagicMock()
        mock_inbox_raw.__truediv__ = MagicMock(return_value=mock_inbox_path)
        mock_file = MagicMock()
        mock_inbox_path.__truediv__.return_value = mock_file

        written_content = []
        def mock_write(content):
            written_content.append(content)

        mock_open = MagicMock()
        mock_open.return_value.__enter__ = MagicMock(return_value=MagicMock(write=mock_write))
        mock_open.return_value.__exit__ = MagicMock(return_value=False)

        update = Mock(spec=Update)
        update.effective_chat.id = -1001234567890
        update.effective_user.id = 12345
        update.effective_user.username = "testuser"
        update.message.message_id = 100
        update.message.date = datetime(2026, 2, 7, 12, 0, 0)

        video = MagicMock()
        video.duration = 150  # 2m 30s
        video.width = 3840
        video.height = 2160
        video.file_size = 104857600  # 100 MB
        video.file_name = "4k-demo.mp4"
        update.message.video = video
        update.message.caption = "4K demo video"
        update.message.text = None

        update.message.reply_text = AsyncMock()

        with patch("builtins.open", mock_open):
            await handle_video_message(update, MagicMock())

        content = written_content[0] if written_content else ""
        assert "duration_seconds: 150" in content
        assert "width: 3840" in content
        assert "height: 2160" in content
        assert "file_size_bytes: 104857600" in content
        assert "file_name: 4k-demo.mp4" in content
        assert "Duration: 2m 30s" in content
        assert "Resolution: 3840x2160" in content
        assert "Size: 100.0 MB" in content


class TestHandleAnimationMessage:
    """Tests for handle_animation_message function."""

    @patch("main.INBOX_RAW", Path("/fake/inbox/raw"))
    @patch("main.TELEGRAM_CHAT_ID", -1001234567890)
    @pytest.mark.asyncio
    async def test_animation_saves_metadata_only(self):
        """Test that animation handler saves metadata without downloading."""
        from main import handle_animation_message

        written_content = []
        def mock_write(content):
            written_content.append(content)

        mock_open = MagicMock()
        mock_open.return_value.__enter__ = MagicMock(return_value=MagicMock(write=mock_write))
        mock_open.return_value.__exit__ = MagicMock(return_value=False)

        update = Mock(spec=Update)
        update.effective_chat.id = -1001234567890
        update.effective_user.id = 12345
        update.effective_user.username = "testuser"
        update.message.message_id = 200
        update.message.date = datetime(2026, 2, 26, 7, 0, 0)

        animation = MagicMock()
        animation.duration = 5
        animation.width = 640
        animation.height = 480
        animation.file_size = 284339
        animation.file_name = "progress.mp4"
        update.message.animation = animation
        update.message.caption = "SVG translation demo"
        update.message.text = None

        update.message.reply_text = AsyncMock(return_value=MagicMock())

        with patch("builtins.open", mock_open):
            await handle_animation_message(update, MagicMock())

        # Verify metadata was written
        content = written_content[0] if written_content else ""
        assert "source: telegram_video" in content
        assert "duration_seconds: 5" in content
        assert "width: 640" in content
        assert "Caption: SVG translation demo" in content
        assert "https://t.me/c/" in content

        # Verify reply mentions metadata, not file download
        call_args = update.message.reply_text.call_args
        assert "Saved video metadata:" in call_args[0][0]
        assert "_video.md" in call_args[0][0]

    @patch("main.INBOX_RAW")
    @patch("main.TELEGRAM_CHAT_ID", -1001234567890)
    @pytest.mark.asyncio
    async def test_animation_rejects_wrong_chat(self, mock_inbox_raw):
        """Test that animation from wrong chat is rejected."""
        from main import handle_animation_message

        update = Mock(spec=Update)
        update.effective_chat.id = -9999999999
        update.message.reply_text = AsyncMock()

        await handle_animation_message(update, MagicMock())
        update.message.reply_text.assert_not_called()


class TestHandleAudioMessage:
    """Tests for handle_audio_message function."""

    @patch("main.save_voice_message")
    @patch("main.INBOX_RAW")
    @patch("main.TELEGRAM_CHAT_ID", -1001234567890)
    @pytest.mark.asyncio
    async def test_audio_transcribes_like_voice(self, mock_inbox_raw, mock_save_voice):
        """Test that audio messages are transcribed like voice messages."""
        from main import handle_audio_message

        # Mock save_voice_message return
        mock_save_voice.return_value = (
            Path("/fake/audio.m4a"),
            Path("/fake/transcript.txt"),
            "This is the transcribed text."
        )

        update = Mock(spec=Update)
        update.effective_chat.id = -1001234567890
        update.effective_user.id = 12345
        update.effective_user.username = "testuser"
        update.message.message_id = 300
        update.message.date = datetime(2026, 2, 26, 8, 0, 0)

        audio = MagicMock()
        audio.file_name = "recording.m4a"
        file_mock = AsyncMock()
        file_mock.file_path = "https://api.telegram.org/file/bot123/audio.m4a"
        audio.get_file = AsyncMock(return_value=file_mock)
        update.message.audio = audio

        update.message.reply_text = AsyncMock(return_value=MagicMock())

        await handle_audio_message(update, MagicMock())

        # Verify save_voice_message was called
        mock_save_voice.assert_called_once()

        # Verify reply was sent
        update.message.reply_text.assert_called_once()

    @patch("main.INBOX_RAW")
    @patch("main.TELEGRAM_CHAT_ID", -1001234567890)
    @pytest.mark.asyncio
    async def test_audio_rejects_wrong_chat(self, mock_inbox_raw):
        """Test that audio from wrong chat is rejected."""
        from main import handle_audio_message

        update = Mock(spec=Update)
        update.effective_chat.id = -9999999999
        update.message.reply_text = AsyncMock()

        await handle_audio_message(update, MagicMock())
        update.message.reply_text.assert_not_called()


class TestDocumentVideoShortcut:
    """Tests for video file detection in handle_document_message."""

    @patch("main.INBOX_RAW")
    @patch("main.TELEGRAM_CHAT_ID", -1001234567890)
    @pytest.mark.asyncio
    async def test_mp4_document_saves_metadata_only(self, mock_inbox_raw):
        """Test that MP4 sent as document saves metadata without downloading."""
        from main import handle_document_message

        mock_inbox_path = MagicMock()
        mock_inbox_raw.__truediv__ = MagicMock(return_value=mock_inbox_path)

        written_content = []
        def mock_write(content):
            written_content.append(content)

        mock_open = MagicMock()
        mock_open.return_value.__enter__ = MagicMock(return_value=MagicMock(write=mock_write))
        mock_open.return_value.__exit__ = MagicMock(return_value=False)

        update = Mock(spec=Update)
        update.effective_chat.id = -1001234567890
        update.effective_user.id = 12345
        update.effective_user.username = "testuser"
        update.message.message_id = 400
        update.message.date = datetime(2026, 2, 26, 9, 0, 0)

        document = MagicMock()
        document.file_name = "screen_recording.mp4"
        # get_file should NOT be called for video documents
        document.get_file = AsyncMock()
        update.message.document = document
        update.message.caption = "Demo recording"

        update.message.reply_text = AsyncMock(return_value=MagicMock())

        with patch("builtins.open", mock_open):
            await handle_document_message(update, MagicMock())

        # Verify metadata was written with video source
        content = written_content[0] if written_content else ""
        assert "source: telegram_video" in content
        assert "https://t.me/c/" in content

        # Verify file was NOT downloaded
        document.get_file.assert_not_called()

        # Verify reply mentions metadata
        call_args = update.message.reply_text.call_args
        assert "Saved video metadata:" in call_args[0][0]

    @patch("main.INBOX_RAW")
    @patch("main.TELEGRAM_CHAT_ID", -1001234567890)
    @pytest.mark.asyncio
    async def test_mov_document_saves_metadata_only(self, mock_inbox_raw):
        """Test that MOV sent as document also triggers video shortcut."""
        from main import handle_document_message

        mock_inbox_path = MagicMock()
        mock_inbox_raw.__truediv__ = MagicMock(return_value=mock_inbox_path)

        written_content = []
        def mock_write(content):
            written_content.append(content)

        mock_open = MagicMock()
        mock_open.return_value.__enter__ = MagicMock(return_value=MagicMock(write=mock_write))
        mock_open.return_value.__exit__ = MagicMock(return_value=False)

        update = Mock(spec=Update)
        update.effective_chat.id = -1001234567890
        update.effective_user.id = 12345
        update.effective_user.username = "testuser"
        update.message.message_id = 401
        update.message.date = datetime(2026, 2, 26, 9, 0, 0)

        document = MagicMock()
        document.file_name = "video.mov"
        document.get_file = AsyncMock()
        update.message.document = document
        update.message.caption = None

        update.message.reply_text = AsyncMock(return_value=MagicMock())

        with patch("builtins.open", mock_open):
            await handle_document_message(update, MagicMock())

        content = written_content[0] if written_content else ""
        assert "source: telegram_video" in content
        document.get_file.assert_not_called()


class TestWithRetries:
    """Tests for with_retries - exponential backoff around network calls."""

    @pytest.mark.asyncio
    async def test_returns_result_without_retrying(self):
        """A call that succeeds first time is not retried."""
        from main import with_retries

        operation = AsyncMock(return_value="ok")
        with patch("main.asyncio.sleep", AsyncMock()) as mock_sleep:
            result = await with_retries("test", operation)

        assert result == "ok"
        assert operation.call_count == 1
        mock_sleep.assert_not_called()

    @pytest.mark.asyncio
    async def test_retries_timeout_then_succeeds(self):
        """A timeout is retried and the later success is returned."""
        from telegram.error import TimedOut
        from main import with_retries

        operation = AsyncMock(side_effect=[TimedOut(), TimedOut(), "ok"])
        with patch("main.asyncio.sleep", AsyncMock()) as mock_sleep:
            result = await with_retries("test", operation)

        assert result == "ok"
        assert operation.call_count == 3
        assert [call.args[0] for call in mock_sleep.call_args_list] == [1, 2]

    @pytest.mark.asyncio
    async def test_raises_after_max_retries(self):
        """After the last attempt the original error propagates."""
        from telegram.error import TimedOut
        from main import with_retries

        operation = AsyncMock(side_effect=TimedOut())
        with patch("main.asyncio.sleep", AsyncMock()):
            with pytest.raises(TimedOut):
                await with_retries("test", operation)

        assert operation.call_count == 3

    @pytest.mark.asyncio
    async def test_does_not_retry_bad_request(self):
        """BadRequest fails the same way every time, so it is raised at once."""
        from telegram.error import BadRequest
        from main import with_retries

        operation = AsyncMock(side_effect=BadRequest("message not found"))
        with patch("main.asyncio.sleep", AsyncMock()) as mock_sleep:
            with pytest.raises(BadRequest):
                await with_retries("test", operation)

        assert operation.call_count == 1
        mock_sleep.assert_not_called()


ARTICLE = "base line 1\nline 2\nline 3\nline 4\nline 5\n"
REMOTE_LINE_1 = "remote line 1\nline 2\nline 3\nline 4\nline 5\n"
LOCAL_LINE_1 = "local line 1\nline 2\nline 3\nline 4\nline 5\n"
LOCAL_LINE_5 = "base line 1\nline 2\nline 3\nline 4\nlocal line 5\n"


def run_git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)


@pytest.fixture
def hermetic_git(tmp_path, monkeypatch):
    """Keep test repositories independent of the developer's git configuration."""
    empty_config = tmp_path / "empty-gitconfig"
    empty_config.write_text("")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(empty_config))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{role}_NAME", "Bot Test")
        monkeypatch.setenv(f"GIT_{role}_EMAIL", "bot@example.com")


def publishing_repo(root):
    """A clone that tracks a bare remote, like the server checkout."""
    run_git(root, "init", "--bare", "-b", "master", "--quiet", "origin")
    run_git(root, "clone", "--quiet", "origin", "repo")
    repo = root / "repo"
    (repo / "code.py").write_text("print('bot')\n")
    (repo / "article.md").write_text(ARTICLE)
    run_git(repo, "add", ".")
    run_git(repo, "commit", "--quiet", "-m", "Initial")
    run_git(repo, "push", "--quiet", "-u", "origin", "master")
    return repo


def commit_in(cwd, message, files):
    for name, content in files.items():
        path = cwd / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
    run_git(cwd, "add", "-A")
    run_git(cwd, "commit", "--quiet", "-m", message)
    return run_git(cwd, "rev-parse", "HEAD").stdout.strip()


def remote_commit(root, message, files):
    """Land a commit on the remote through another clone, like a merged pull request."""
    other = root / "other"
    if not other.exists():
        run_git(root, "clone", "--quiet", "origin", "other")
    sha = commit_in(other, message, files)
    run_git(other, "push", "--quiet", "origin", "master")
    return sha


def remote_head(repo):
    return run_git(repo, "ls-remote", "origin", "refs/heads/master").stdout.split()[0]


class TestPushProcessedChanges:
    def test_uncommitted_edits_do_not_block_push_when_up_to_date(self, tmp_path, hermetic_git):
        """The 29 Nov failure: a permanently dirty server tree with nothing to rebase."""
        from main import push_processed_changes

        repo = publishing_repo(tmp_path)
        note = "inbox/raw/20261129_185811_AlexeyDTC_msg5085_transcript.txt"
        commit_in(repo, "Process inbox: notes", {"inbox/used/note.md": "processed\n"})
        (repo / "code.py").write_text("uncommitted vision edit\n")
        (repo / "article.md").unlink()
        (repo / note).parent.mkdir(parents=True, exist_ok=True)
        (repo / note).write_text("saved note, not processed yet\n")

        assert push_processed_changes(repo) is None

        assert remote_head(repo) == run_git(repo, "rev-parse", "HEAD").stdout.strip()
        assert (repo / "code.py").read_text() == "uncommitted vision edit\n"
        assert not (repo / "article.md").exists()
        assert (repo / note).read_text() == "saved note, not processed yet\n"
        assert run_git(repo, "stash", "list").stdout == ""

    def test_uncommitted_edits_survive_rebasing_onto_new_remote_commits(self, tmp_path, hermetic_git):
        from main import push_processed_changes

        repo = publishing_repo(tmp_path)
        remote_sha = remote_commit(tmp_path, "Merged fix", {"process/process.md": "new instructions\n"})
        commit_in(repo, "Process inbox: notes", {"inbox/used/note.md": "processed\n"})
        (repo / "code.py").write_text("uncommitted vision edit\n")

        assert push_processed_changes(repo) is None

        assert run_git(repo, "rev-parse", "HEAD").stdout.strip() == remote_head(repo)
        assert run_git(repo, "merge-base", "--is-ancestor", remote_sha, "HEAD").returncode == 0
        assert (repo / "process/process.md").read_text() == "new instructions\n"
        assert (repo / "code.py").read_text() == "uncommitted vision edit\n"
        assert run_git(repo, "stash", "list").stdout == ""

    def test_only_remote_commits_arrive_under_uncommitted_edits(self, tmp_path, hermetic_git):
        """A deploy: the server has no local commits and its edits sit in changed files."""
        from main import push_processed_changes

        repo = publishing_repo(tmp_path)
        remote_sha = remote_commit(tmp_path, "Merged fix", {"article.md": REMOTE_LINE_1})
        (repo / "article.md").write_text(LOCAL_LINE_5)

        assert push_processed_changes(repo) is None

        assert run_git(repo, "rev-parse", "HEAD").stdout.strip() == remote_sha
        assert (repo / "article.md").read_text() == "remote line 1\nline 2\nline 3\nline 4\nlocal line 5\n"
        assert run_git(repo, "stash", "list").stdout == ""

    def test_clean_tree_is_rebased_without_the_stash(self, tmp_path, hermetic_git):
        from main import push_processed_changes

        repo = publishing_repo(tmp_path)
        remote_commit(tmp_path, "Merged fix", {"process/process.md": "new instructions\n"})
        commit_in(repo, "Process inbox: notes", {"inbox/used/note.md": "processed\n"})
        commands = []
        real_run = subprocess.run

        def recording_run(args, **kwargs):
            commands.append(args)
            return real_run(args, **kwargs)

        with patch("main.subprocess.run", side_effect=recording_run):
            assert push_processed_changes(repo) is None

        assert ["git", "pull", "--rebase"] in commands
        assert not any("--autostash" in args for args in commands)
        assert run_git(repo, "status", "--porcelain").stdout == ""

    def test_conflicting_uncommitted_edits_are_parked_and_commits_still_push(self, tmp_path, hermetic_git):
        """Conflict markers must not stay in a live bot directory."""
        from main import push_processed_changes

        repo = publishing_repo(tmp_path)
        remote_sha = remote_commit(tmp_path, "Merged fix", {"article.md": REMOTE_LINE_1})
        commit_in(repo, "Process inbox: notes", {"inbox/used/note.md": "processed\n"})
        (repo / "article.md").write_text(LOCAL_LINE_1)

        warning = push_processed_changes(repo)

        assert "article.md" in warning and "stash@{0}" in warning
        assert run_git(repo, "rev-parse", "HEAD").stdout.strip() == remote_head(repo)
        assert run_git(repo, "merge-base", "--is-ancestor", remote_sha, "HEAD").returncode == 0
        assert (repo / "article.md").read_text() == REMOTE_LINE_1
        assert run_git(repo, "status", "--porcelain").stdout == ""
        assert "article.md" in run_git(repo, "stash", "show", "--name-only", "stash@{0}").stdout

    def test_conflicting_commits_undo_the_rebase_and_never_push(self, tmp_path, hermetic_git):
        from main import push_processed_changes

        repo = publishing_repo(tmp_path)
        remote_sha = remote_commit(tmp_path, "Merged fix", {"article.md": REMOTE_LINE_1})
        local_sha = commit_in(repo, "Process inbox: notes", {
            "inbox/used/note.md": "processed\n", "article.md": LOCAL_LINE_1,
        })

        with pytest.raises(RuntimeError, match="article.md") as error:
            push_processed_changes(repo)

        assert "nothing was pushed" in str(error.value)
        assert run_git(repo, "rev-parse", "HEAD").stdout.strip() == local_sha
        assert remote_head(repo) == remote_sha
        assert run_git(repo, "status", "--porcelain").stdout == ""
        assert not (repo / ".git" / "rebase-merge").exists()
        assert not (repo / ".git" / "rebase-apply").exists()

    def test_unfinished_rebase_is_reported_and_left_alone(self, tmp_path, hermetic_git):
        """State left by an interrupted run is named, never forced or discarded."""
        from main import push_processed_changes

        repo = publishing_repo(tmp_path)
        remote_sha = remote_commit(tmp_path, "Merged fix", {"article.md": REMOTE_LINE_1})
        commit_in(repo, "Process inbox: notes", {
            "inbox/used/note.md": "processed\n", "article.md": LOCAL_LINE_1,
        })
        run_git(repo, "fetch", "--quiet", "origin")
        stopped = subprocess.run(["git", "rebase", "origin/master"], cwd=repo, capture_output=True, text=True)
        assert stopped.returncode != 0
        head = run_git(repo, "rev-parse", "HEAD").stdout

        with pytest.raises(RuntimeError, match="git rebase --continue") as error:
            push_processed_changes(repo)

        assert "nothing was pushed" in str(error.value)
        assert (repo / ".git" / "rebase-merge").exists()
        assert run_git(repo, "rev-parse", "HEAD").stdout == head
        assert remote_head(repo) == remote_sha

    def test_pushes_again_after_a_rejected_push(self, tmp_path):
        from main import push_processed_changes

        answers = {
            "fetch": Mock(returncode=0),
            "rev-list": Mock(returncode=0, stdout="1\t0\n"),
            "rev-parse": Mock(returncode=0, stdout=".git\n"),
            "ls-files": Mock(returncode=0, stdout=""),
        }
        pushes = iter([Mock(returncode=1, stderr=""), Mock(returncode=0)])
        with patch("main.subprocess.run", side_effect=lambda args, **kwargs: (
            next(pushes) if args[1] == "push" else answers[args[1]]
        )) as run:
            push_processed_changes(tmp_path)
        assert [call.args[0][1] for call in run.call_args_list].count("push") == 2

    def test_failed_pull_never_pushes_and_names_the_cause(self, tmp_path):
        from main import push_processed_changes

        answers = {
            "fetch": Mock(returncode=0),
            "rev-list": Mock(returncode=0, stdout="0\t2\n"),
            "rev-parse": Mock(returncode=0, stdout=".git\n"),
            "ls-files": Mock(returncode=0, stdout=""),
            "status": Mock(returncode=0, stdout=" M main.py\n"),
            "pull": Mock(returncode=128, stderr="secret-sentinel\ncannot pull with rebase: You have unstaged changes.\n"),
        }
        with patch("main.subprocess.run", side_effect=lambda args, **kwargs: answers[args[1]]) as run:
            with pytest.raises(RuntimeError, match="uncommitted changes to tracked files") as error:
                push_processed_changes(tmp_path)
        assert "secret-sentinel" not in str(error.value)
        commands = [call.args[0] for call in run.call_args_list]
        assert ["git", "pull", "--rebase", "--autostash"] in commands
        assert not any(args[1] == "push" for args in commands)

    def test_failed_push_does_not_report_success_or_expose_git_output(self, tmp_path):
        from main import push_processed_changes

        answers = {
            "fetch": Mock(returncode=0),
            "rev-list": Mock(returncode=0, stdout="1\t0\n"),
            "rev-parse": Mock(returncode=0, stdout=".git\n"),
            "ls-files": Mock(returncode=0, stdout=""),
            "push": Mock(returncode=128, stderr="fatal: unable to access 'https://user:secret-sentinel@github.com/x.git/': failed\n"),
        }
        with patch("main.subprocess.run", side_effect=lambda args, **kwargs: answers[args[1]]):
            with pytest.raises(RuntimeError, match="GitHub is unreachable") as error:
                push_processed_changes(tmp_path)
        assert "secret-sentinel" not in str(error.value)

    def test_log_output_drops_url_credentials(self):
        from main import _without_credentials

        assert _without_credentials("fatal: unable to access 'https://user:token@github.com/x.git/'") == (
            "fatal: unable to access 'https://github.com/x.git/'"
        )
        assert _without_credentials("git@github.com:alexeygrigorev/repo.git") == "git@github.com:alexeygrigorev/repo.git"

    def test_summary_shrinks_to_make_room_for_a_warning(self):
        from main import fit_summary

        assert fit_summary("short", None) == "short"
        marker = "\n... (truncated)"
        assert fit_summary("x" * 5000, None) == "x" * (3800 - len(marker)) + marker
        warning = "W" * 200
        fitted = fit_summary("x" * 5000, warning)
        assert len(f"\n{warning}\n" + fitted) <= 3800
        assert fitted.endswith(marker)


class TestDownloadFile:
    """Tests for download_file."""

    async def test_download_survives_removed_ca_file_and_creates_inbox(self, tmp_path, monkeypatch):
        """A running bot retains trust roots even if its virtualenv disappears."""
        import certifi
        import httpx
        from main import download_file

        missing = str(tmp_path / "removed-venv" / "cacert.pem")
        monkeypatch.setattr(certifi, "where", lambda: missing)
        monkeypatch.setenv("SSL_CERT_FILE", missing)
        response = httpx.Response(200, content=b"voice", request=httpx.Request("GET", "https://example.com"))
        destination = tmp_path / "inbox" / "raw" / "voice.ogg"
        # Construct the real client/SSL transport; mock only the network call.
        with patch.object(httpx.AsyncClient, "get", AsyncMock(return_value=response)):
            await download_file("https://example.com", destination)
        assert destination.read_bytes() == b"voice"

    async def test_failed_transcription_preserves_audio(self, tmp_path):
        from main import save_voice_message

        async def download(url, destination):
            destination.write_bytes(b"original audio")

        with patch("main.INBOX_RAW", tmp_path), patch("main.download_file", download), \
             patch("main.groq_client") as groq:
            groq.audio.transcriptions.create.side_effect = RuntimeError("unavailable")
            with pytest.raises(RuntimeError):
                await save_voice_message("https://example.com", 1, "alexey", datetime(2026, 11, 29), 5085)
        assert (tmp_path / "20261129_000000_alexey_msg5085.ogg").read_bytes() == b"original audio"

    async def test_voice_transcript_saved_before_audio_removed(self, tmp_path):
        from main import save_voice_message

        async def download(url, destination):
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(b"original audio")

        with patch("main.INBOX_RAW", tmp_path / "raw"), patch("main.download_file", download), \
             patch("main.groq_client") as groq:
            groq.audio.transcriptions.create.return_value = "Recovered voice note"
            audio, transcript, text = await save_voice_message(
                "https://example.com", 1, "alexey", datetime(2026, 11, 29), 5085
            )
        assert transcript.exists()
        assert text in transcript.read_text()
        assert not audio.exists()

    @pytest.mark.asyncio
    async def test_writes_content_after_retry(self, tmp_path):
        """A timed-out download is retried and the file still lands on disk."""
        import httpx
        from main import download_file

        response = MagicMock()
        response.content = b"audio-bytes"
        response.raise_for_status = MagicMock()

        client = MagicMock()
        client.get = AsyncMock(side_effect=[httpx.ReadTimeout("timeout"), response])
        client.__aenter__ = AsyncMock(return_value=client)
        client.__aexit__ = AsyncMock(return_value=False)

        destination = tmp_path / "voice.ogg"
        with patch("main.httpx.AsyncClient", return_value=client):
            with patch("main.asyncio.sleep", AsyncMock()):
                await download_file("https://example.com/voice.ogg", destination)

        assert destination.read_bytes() == b"audio-bytes"
        assert client.get.call_count == 2


class TestSafeReply:
    """Tests for safe_reply."""

    @pytest.mark.asyncio
    async def test_retries_timeout(self):
        """A reply that times out once is sent again."""
        from telegram.error import TimedOut
        from main import safe_reply

        sent = MagicMock()
        message = MagicMock()
        message.reply_text = AsyncMock(side_effect=[TimedOut(), sent])

        with patch("main.asyncio.sleep", AsyncMock()):
            result = await safe_reply(message, "Saved: voice.ogg")

        assert result is sent
        assert message.reply_text.call_count == 2

    @pytest.mark.asyncio
    async def test_falls_back_when_all_retries_fail(self):
        """When every attempt times out, a short plain message is sent instead."""
        from telegram.error import TimedOut
        from main import safe_reply

        fallback = MagicMock()
        message = MagicMock()
        message.reply_text = AsyncMock(
            side_effect=[TimedOut(), TimedOut(), TimedOut(), fallback]
        )

        with patch("main.asyncio.sleep", AsyncMock()):
            result = await safe_reply(message, "Saved: voice.ogg")

        assert result is fallback
        assert message.reply_text.call_args.args[0] == "Saved (reply failed)"
