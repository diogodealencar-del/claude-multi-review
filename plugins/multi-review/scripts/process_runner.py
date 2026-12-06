"""Experimental process runner. Not a filesystem isolation boundary."""
from dataclasses import dataclass
from pathlib import Path
import os
import signal
import subprocess


@dataclass(frozen=True)
class ProcessResult:
    status: str
    output: str


def run_process(argv: list[str], prompt: str, workspace: Path,
                timeout: float = 120) -> ProcessResult:
    if not argv or not Path(argv[0]).is_absolute():
        raise ValueError("Absolute executable required")
    if not workspace.is_absolute() or not workspace.is_dir():
        raise ValueError("Existing absolute workspace required")
    if timeout <= 0:
        raise ValueError("Positive timeout required")
    try:
        process = subprocess.Popen(
            argv, cwd=workspace, stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, encoding="utf-8", errors="replace",
            start_new_session=True, shell=False,
        )
    except OSError:
        return ProcessResult("unavailable", "Provider could not start")
    try:
        stdout, _ = process.communicate(prompt, timeout=timeout)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.communicate()
        return ProcessResult("timeout", "Provider exceeded timeout")
    if process.returncode:
        return ProcessResult("error", f"Provider exited with status {process.returncode}")
    if not stdout.strip():
        return ProcessResult("error", "Provider returned no output")
    return ProcessResult("ok", stdout)
