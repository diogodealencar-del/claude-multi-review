"""Capture the tracked Git diff (staged + unstaged vs HEAD) as an immutable snapshot.

The diff is written by this process to a private temporary file, so it never passes
through a shell heredoc or a model transcription. The caller shows the file to the
user, obtains consent, and later passes the file on stdin together with --expect-sha256.
"""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile

MAX_DIFF_BYTES = 65536
GIT_DIFF = ["git", "--no-pager", "diff", "--no-ext-diff", "--no-textconv",
            "--no-color", "--ignore-submodules=all", "HEAD", "--"]
BINARY_MARKER = re.compile(rb"^(Binary files .* differ|GIT binary patch)$", re.M)


def _git(*args):
    return subprocess.run(["git", "--no-pager", *args], capture_output=True,
                          stdin=subprocess.DEVNULL, shell=False)


def _bounded_diff():
    """Run git diff, keeping at most MAX_DIFF_BYTES + 1 bytes; returns (data, status)."""
    process = subprocess.Popen(GIT_DIFF, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                               stdin=subprocess.DEVNULL, shell=False)
    data = process.stdout.read(MAX_DIFF_BYTES + 1)
    if len(data) > MAX_DIFF_BYTES:
        process.kill()  # stop git early; the oversized result is rejected anyway
    process.stdout.close()
    status = process.wait()
    return data, (0 if len(data) > MAX_DIFF_BYTES else status)


def capture():
    """Return (path, size, sha256) or raise ValueError with a user-facing reason."""
    try:
        inside = _git("rev-parse", "--is-inside-work-tree")
    except OSError:
        raise ValueError("git is not available")
    if inside.returncode != 0 or inside.stdout.strip() != b"true":
        raise ValueError("current directory is not inside a Git work tree")
    if _git("rev-parse", "--verify", "--quiet", "HEAD").returncode != 0:
        raise ValueError("repository has no HEAD commit to compare against")
    data, status = _bounded_diff()
    if len(data) > MAX_DIFF_BYTES:
        raise ValueError(f"diff exceeds the {MAX_DIFF_BYTES}-byte limit; "
                         "narrow the scope explicitly")
    if status != 0:
        raise ValueError(f"git diff failed with status {status}")
    if not data.strip():
        raise ValueError("no tracked changes relative to HEAD")
    if b"\x00" in data or BINARY_MARKER.search(data):
        raise ValueError("binary content in diff; not supported")
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        raise ValueError("diff is not valid UTF-8")
    directory = tempfile.mkdtemp(prefix="multi-review-snapshot-")  # mode 0700
    path = os.path.join(directory, "snapshot.diff")
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
    except BaseException:
        shutil.rmtree(directory, ignore_errors=True)
        raise
    return path, len(data), hashlib.sha256(data).hexdigest()


def main() -> int:
    try:
        path, size, digest = capture()
    except ValueError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2
    print(f"SNAPSHOT_PATH={path}")
    print(f"SNAPSHOT_BYTES={size}")
    print(f"SNAPSHOT_SHA256={digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
