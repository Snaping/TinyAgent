"""AppleScript execution utilities for MacOS."""
from __future__ import annotations

import platform
import subprocess


def ensure_macos() -> bool:
    """Check if running on MacOS. Returns True if MacOS, False otherwise."""
    return platform.system() == "Darwin"


def run_applescript(script: str) -> str:
    """
    Run the given AppleScript using osascript and return the result.

    Args:
        script: The AppleScript source code.

    Returns:
        The stdout output from osascript.

    Raises:
        subprocess.CalledProcessError: If osascript exits with a non-zero code.
    """
    args = ["osascript", "-e", script]
    return subprocess.check_output(args, universal_newlines=True)


def run_applescript_capture(script: str) -> tuple[str, str]:
    """
    Run AppleScript and capture both stdout and stderr.

    Args:
        script: The AppleScript source code.

    Returns:
        A tuple of (stdout, stderr).
    """
    args = ["osascript", "-e", script]
    result = subprocess.run(args, capture_output=True, text=True, check=False)
    return result.stdout, result.stderr


def run_command(command: list[str]) -> tuple[str, str]:
    """
    Execute a shell command and return (stdout, stderr).

    Args:
        command: The command and arguments as a list.

    Returns:
        A tuple of (stdout, stderr).
    """
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    return result.stdout, result.stderr
