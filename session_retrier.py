"""Session Retrier - handles auto-resume when Claude session crashes.

When a Claude session is interrupted (non-zero exit code), this class:
1. Detects the crash via exit code
2. Reads the saved session_id
3. Automatically retries with --resume and a continuation prompt
4. Sends user feedback via Telegram about the retry
"""

import json
import subprocess
from pathlib import Path
from typing import Callable, Optional

from claude_runner import ClaudeRunner


AUTH_ERROR = (
    "Claude authentication failed. Renew the bot account's Claude login with "
    "`claude auth login` on the server, then run /process again. "
    "Inbox notes are preserved. Authentication failures are not retried."
)


def authentication_failed(stdout: str, stderr: str) -> bool:
    """Recognize CLI auth failures in either stream, including JSON events."""
    # Tool results and successful prose may quote an authentication error (for
    # example in an article about OAuth). Only inspect CLI failure events.
    failures = [stderr]
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            failures.append(line)
            continue
        if isinstance(event, dict) and (
            event.get("error") or event.get("is_error") or event.get("type") == "error"
        ):
            failures.append(json.dumps(event))
    output = "\n".join(failures).lower()
    return any(marker in output for marker in (
        "failed to authenticate", "oauth session expired", "authentication_error", "authentication_failed",
        "invalid_api_key", "invalid api key", "please run /login",
        "not logged in", "invalid_grant",
    ))


class SessionRetrier:
    """Handles automatic retry of crashed Claude sessions."""

    MAX_RETRIES = 3

    def __init__(self, repo_path: Path, logs_dir: Path):
        self.repo_path = repo_path
        self.logs_dir = logs_dir

    def get_commit_hash(self) -> str:
        """Get current git commit hash."""
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=self.repo_path,
            capture_output=True,
            text=True,
            timeout=5
        )
        return result.stdout.strip()

    def inbox_raw_files(self) -> list[str]:
        """Return names of files in inbox/raw/ (excluding .gitkeep and hidden files)."""
        raw_dir = self.repo_path / "inbox" / "raw"
        if not raw_dir.exists():
            return []
        return [p.name for p in raw_dir.iterdir() if p.is_file() and not p.name.startswith(".")]

    def get_session_id(self) -> Optional[str]:
        """Get saved session ID if it exists."""
        session_file = self.repo_path / ".tmp" / "claude_session_id.txt"
        if session_file.exists():
            try:
                return session_file.read_text().strip()
            except:
                pass
        return None

    async def report_run_result(self, stdout: str, chat_id: int, bot) -> None:
        """Forward final explanations and permission denials as plain Telegram text."""
        results = []
        denied_tools = set()
        for line in stdout.splitlines():
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(event, dict) or event.get("type") != "result":
                continue
            if event.get("parent_tool_use_id"):
                continue
            result = event.get("result")
            if isinstance(result, str) and result.strip() and result not in results:
                results.append(result)
            for denial in event.get("permission_denials") or []:
                if isinstance(denial, dict) and denial.get("tool_name"):
                    denied_tools.add(denial["tool_name"])

        reports = []
        if denied_tools:
            # Tool inputs can contain credentials; report only tool names.
            reports.append("Permission denied for: " + ", ".join(sorted(denied_tools)))
        reports.extend(results)
        for report in reports:
            for offset in range(0, len(report), 3500):
                await bot.send_message(
                    chat_id=chat_id, text=report[offset:offset + 3500], parse_mode=None
                )

    async def run_with_auto_retry(
        self,
        chat_id: int,
        bot,
        on_progress: Callable[[str], None],
        session_id: Optional[str] = None
    ) -> tuple[bool, Optional[str], Optional[str]]:
        """
        Run Claude with automatic retry on session crash.

        Only retries when Claude crashes (non-zero exit code).
        A successful exit (code 0) with no commit is treated as
        "nothing to process" - not a failure.

        Returns:
            (success, commit_hash, error_message)
        """
        commit_before = self.get_commit_hash()
        raw_before = self.inbox_raw_files()
        print(f"[SessionRetrier] Commit before: {commit_before[:8]}", flush=True)
        print(f"[SessionRetrier] Inbox files before: {len(raw_before)}", flush=True)

        # First attempt (or resume if session_id provided)
        runner = ClaudeRunner(self.repo_path, self.logs_dir, session_id=session_id)

        import asyncio
        returncode, stdout, stderr = await asyncio.to_thread(
            runner.run_process_command,
            on_progress=on_progress
        )

        if authentication_failed(stdout, stderr):
            return False, None, AUTH_ERROR

        await self.report_run_result(stdout, chat_id, bot)

        if returncode == 0:
            commit_after = self.get_commit_hash()
            print(f"[SessionRetrier] Commit after: {commit_after[:8]}", flush=True)
            if commit_after != commit_before:
                return True, commit_after, None
            # No new commit - check if there were files that should have been processed
            if raw_before:
                remaining = self.inbox_raw_files()
                print(f"[SessionRetrier] Session exited 0 but made no commit; {len(remaining)} files still in inbox/raw", flush=True)
                return False, None, (
                    f"Session exited successfully but made no commit. "
                    f"{len(raw_before)} files were in inbox/raw; {len(remaining)} remain unprocessed. "
                    f"Claude likely got stuck (e.g., permission denial or waiting for input). "
                    f"Check the latest run log in claude_runs/."
                )
            print(f"[SessionRetrier] Session completed successfully with no new commit (nothing to process)", flush=True)
            return True, None, None

        # Session crashed - enter retry loop
        print(f"[SessionRetrier] Session crashed (exit code {returncode}), will attempt resume", flush=True)
        return await self._retry_loop(
            chat_id, bot, on_progress, commit_before, returncode, raw_before
        )

    async def _retry_loop(
        self,
        chat_id: int,
        bot,
        on_progress: Callable[[str], None],
        commit_before: str,
        last_returncode: int,
        raw_before: Optional[list[str]] = None,
    ) -> tuple[bool, Optional[str], Optional[str]]:
        """Retry loop for crashed sessions."""
        for attempt in range(1, self.MAX_RETRIES + 1):
            session_id = self.get_session_id()
            if not session_id:
                return False, None, f"Session crashed (exit code {last_returncode}) and no session ID saved to resume"

            print(f"[SessionRetrier] Auto-resume attempt {attempt}/{self.MAX_RETRIES}...", flush=True)
            await bot.send_message(
                chat_id=chat_id,
                text=f"Session crashed. Resuming... (attempt {attempt}/{self.MAX_RETRIES})",
                parse_mode=None
            )

            runner = ClaudeRunner(
                self.repo_path,
                self.logs_dir,
                session_id=session_id,
                continuation_prompt="Please continue with the task. You were interrupted before completing it."
            )

            import asyncio
            returncode, stdout, stderr = await asyncio.to_thread(
                runner.run_process_command,
                on_progress=on_progress
            )

            if authentication_failed(stdout, stderr):
                return False, None, AUTH_ERROR

            await self.report_run_result(stdout, chat_id, bot)

            if returncode == 0:
                commit_after = self.get_commit_hash()
                print(f"[SessionRetrier] Commit after retry {attempt}: {commit_after[:8]}", flush=True)
                if commit_after != commit_before:
                    print(f"[SessionRetrier] Success after {attempt} retries!", flush=True)
                    return True, commit_after, None
                if raw_before:
                    remaining = self.inbox_raw_files()
                    print(f"[SessionRetrier] Retry {attempt} exited 0 but made no commit; {len(remaining)} files still in inbox/raw", flush=True)
                    return False, None, (
                        f"Session resumed but made no commit after {attempt} retries. "
                        f"{len(raw_before)} files were in inbox/raw; {len(remaining)} remain unprocessed. "
                        f"Claude likely got stuck (e.g., permission denial or waiting for input)."
                    )
                print(f"[SessionRetrier] Session completed with no new commit after retry {attempt}", flush=True)
                return True, None, None

            last_returncode = returncode
            print(f"[SessionRetrier] Retry {attempt} also crashed (exit code {returncode})", flush=True)

        return False, None, f"Session crashed {self.MAX_RETRIES + 1} times (last exit code {last_returncode})"
