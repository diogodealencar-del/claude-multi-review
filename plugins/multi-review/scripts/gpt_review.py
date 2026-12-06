"""Opt-in GPT diff reviewer. Passes only stdin text to Codex explicitly."""
import argparse
from pathlib import Path
import shutil
import sys
import tempfile

from codex_adapter import MAX_DIFF_BYTES, build_command, build_prompt
from process_runner import run_process


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Opt-in GPT review of a provided diff")
    parser.add_argument("--consent-to-send", action="store_true",
                        help="I authorize transmission of stdin content to OpenAI")
    parser.add_argument("--model", default="gpt-6-luna")
    parser.add_argument("--effort", default="medium", choices=("low", "medium", "high"))
    parser.add_argument("--timeout", type=float, default=120)
    args = parser.parse_args(argv)

    if not args.consent_to_send:
        print("ERROR: explicit --consent-to-send is required", file=sys.stderr)
        return 2
    if not 1 <= args.timeout <= 600:
        print("ERROR: timeout must be between 1 and 600 seconds", file=sys.stderr)
        return 2

    raw = sys.stdin.read(MAX_DIFF_BYTES + 1)
    try:
        prompt = build_prompt(raw)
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


if __name__ == "__main__":
    sys.exit(main())
