"""Opt-in GPT diff reviewer. Passes only stdin text to Codex explicitly."""
import argparse
import hashlib
from pathlib import Path
import re
import shutil
import signal
import sys
import tempfile

from codex_adapter import MAX_DIFF_BYTES, MODEL_PATTERN, build_command, build_prompt
from process_runner import run_process


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Opt-in GPT review of a provided diff")
    parser.add_argument("--consent-to-send", action="store_true",
                        help="I authorize transmission of stdin content to OpenAI")
    parser.add_argument("--model", default="gpt-6-luna")
    parser.add_argument("--effort", default="medium", choices=("low", "medium", "high"))
    parser.add_argument("--timeout", type=float, default=120)
    parser.add_argument("--expect-sha256", help="reject stdin whose SHA-256 differs "
                        "from the snapshot the user approved")
    args = parser.parse_args(argv)

    if not args.consent_to_send:
        print("ERROR: explicit --consent-to-send is required", file=sys.stderr)
        return 2
    if not MODEL_PATTERN.fullmatch(args.model):
        print("ERROR: invalid model identifier", file=sys.stderr)
        return 2
    if args.expect_sha256 is not None and not re.fullmatch(r"[0-9a-fA-F]{64}", args.expect_sha256):
        print("ERROR: --expect-sha256 must be 64 hexadecimal characters", file=sys.stderr)
        return 2
    if not 1 <= args.timeout <= 600:
        print("ERROR: timeout must be between 1 and 600 seconds", file=sys.stderr)
        return 2

    # Read raw bytes: no newline translation, exact hash, strict UTF-8 handled below.
    data = sys.stdin.buffer.read(MAX_DIFF_BYTES + 1)
    if args.expect_sha256 is not None and hashlib.sha256(data).hexdigest() != args.expect_sha256.lower():
        print("ERROR: input does not match the approved snapshot hash", file=sys.stderr)
        return 2
    try:
        prompt = build_prompt(data.decode("utf-8"))
    except UnicodeDecodeError:
        print("ERROR: diff is not valid UTF-8", file=sys.stderr)
        return 2
    except ValueError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2

    executable = shutil.which("codex")
    if not executable:
        print("ERROR: codex not found in PATH", file=sys.stderr)
        return 3

    try:
        with tempfile.TemporaryDirectory(prefix="multi-review-gpt-") as directory:
            workspace = Path(directory).resolve()
            argv = build_command(Path(executable).resolve(), workspace,
                                 args.model, args.effort)
            result = run_process(argv, prompt, workspace, args.timeout)
    except (OSError, ValueError) as error:
        print(f"ERROR: {type(error).__name__}: {error}", file=sys.stderr)
        return 3

    if result.status != "ok":
        print(f"ERROR: GPT {result.status}: {result.output}", file=sys.stderr)
        return 3

    print(result.output, end="" if result.output.endswith("\n") else "\n")
    return 0


def _cancel(signum, _frame):
    raise SystemExit(128 + signum)  # unwinds run_process, which kills the provider


if __name__ == "__main__":
    for _name in ("SIGTERM", "SIGHUP"):  # SIGHUP does not exist on Windows (unsupported)
        if hasattr(signal, _name):
            signal.signal(getattr(signal, _name), _cancel)
    sys.exit(main())
