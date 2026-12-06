"""Experimental process runner. Not a filesystem isolation boundary."""
from dataclasses import dataclass
from pathlib import Path
import os
import signal
import subprocess
import threading
import time

MAX_OUTPUT_BYTES = 1 << 20  # provider stdout above this is treated as an error

# The provider only receives these environment variables (names are matched exactly,
# case-sensitively, or by prefix). Unrelated credentials such as cloud, VCS or other
# AI-vendor tokens are not forwarded. Provider auth variables (OPENAI_*, CODEX_*),
# proxy and CA settings are kept so existing authenticated flows keep working.
ENV_EXACT = frozenset((
    "PATH", "HOME", "USER", "LOGNAME", "LANG", "TERM", "TMPDIR", "TZ",
    "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY",
    "http_proxy", "https_proxy", "all_proxy", "no_proxy",
    "SSL_CERT_FILE", "SSL_CERT_DIR", "REQUESTS_CA_BUNDLE", "CURL_CA_BUNDLE",
    "NODE_EXTRA_CA_CERTS", "__CF_USER_TEXT_ENCODING",
))
ENV_PREFIXES = ("LC_", "XDG_", "OPENAI_", "CODEX_")


def provider_env(environ=None) -> dict:
    """Allowlisted copy of the environment for the provider process."""
    source = os.environ if environ is None else environ
    return {k: v for k, v in source.items()
            if k in ENV_EXACT or k.startswith(ENV_PREFIXES)}


@dataclass(frozen=True)
class ProcessResult:
    status: str
    output: str


def _kill_group(process: subprocess.Popen) -> None:
    """Best effort: SIGKILL the provider's process group and reap it."""
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except OSError:  # ProcessLookupError, or PermissionError for an already-dead group
        pass
    try:
        process.wait(timeout=5)
    except Exception:
        pass


def _write_stdin(stream, data: bytes) -> None:
    try:
        stream.write(data)
    except OSError:  # provider closed its stdin early or was killed
        pass
    finally:
        try:
            stream.close()
        except OSError:
            pass


def _read_stdout(fd: int, chunks: list, state: dict) -> None:
    total = 0
    try:
        while True:
            chunk = os.read(fd, 65536)
            if not chunk:
                return
            total += len(chunk)
            if total > MAX_OUTPUT_BYTES:
                state["exceeded"] = True
                return
            chunks.append(chunk)
    except OSError:
        return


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
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            env=provider_env(), start_new_session=True, shell=False,
        )
    except OSError:
        return ProcessResult("unavailable", "Provider could not start")
    chunks: list = []
    state = {"exceeded": False}
    writer = threading.Thread(target=_write_stdin,
                              args=(process.stdin, prompt.encode("utf-8")), daemon=True)
    reader = threading.Thread(target=_read_stdout,
                              args=(process.stdout.fileno(), chunks, state), daemon=True)
    deadline = time.monotonic() + timeout
    try:
        writer.start()
        reader.start()
        reader.join(timeout)
        if reader.is_alive():
            _kill_group(process)
            return ProcessResult("timeout", "Provider exceeded timeout")
        if state["exceeded"]:
            _kill_group(process)
            return ProcessResult("error", "Provider output exceeded size limit")
        try:
            process.wait(max(deadline - time.monotonic(), 0.001))
        except subprocess.TimeoutExpired:
            _kill_group(process)
            return ProcessResult("timeout", "Provider exceeded timeout")
    except BaseException:
        # Cancellation (KeyboardInterrupt, SystemExit from a signal handler, ...):
        # the provider runs in its own session and would otherwise be orphaned.
        _kill_group(process)
        raise
    finally:
        reader.join(1)
        process.stdout.close()
    if process.returncode:
        return ProcessResult("error", f"Provider exited with status {process.returncode}")
    stdout = b"".join(chunks).decode("utf-8", errors="replace")
    if not stdout.strip():
        return ProcessResult("error", "Provider returned no output")
    return ProcessResult("ok", stdout)
