# Release process for v0.1.0-beta.1

Nothing below has been executed by the development session: no commit, push, merge, tag or release exists. Run the steps yourself, in order, from the repository root on branch `feat/multi-review-mvp`.

## 1. Install, update, uninstall (end users)

```sh
# install
claude plugin marketplace add diogodealencar-del/claude-multi-review
claude plugin install multi-review@claude-multi-review        # add --scope project|local if desired
# update (then restart Claude Code)
claude plugin marketplace update claude-multi-review
claude plugin update multi-review@claude-multi-review
# uninstall
claude plugin uninstall multi-review@claude-multi-review
claude plugin marketplace remove claude-multi-review
```

Use inside Claude Code: `/multi-review:doctor`, then `/multi-review:review [gpt|gemini|all] [--model M] [--effort low|medium|high]`. The marketplace add only works after the code is on the default branch of the GitHub repository (and, if the repository is private, with working Git credentials).

## 2. Final interactive validation of the snapshot flow (synthetic, disposable repository)

This step sends synthetic content to OpenAI and/or Google. Skip any provider you do not want to use. The installed plugin `multi-review@claude-multi-review` reads from the working tree (confirm with `claude plugin list`), so it already contains the final code; restart Claude Code if a session was open.

```sh
rm -rf /tmp/mr-sandbox && mkdir /tmp/mr-sandbox && cd /tmp/mr-sandbox
git init -q
printf 'def divide(a, b):\n    return a / b\n' > calc.py
git add calc.py && git -c user.name=t -c user.email=t@example.invalid commit -qm base
printf 'def divide(a, b):\n    return a // b\n' > calc.py     # tracked change to review
printf 'untracked, must never be sent\n' > untracked.txt
git status --short            # expect:  M calc.py  and  ?? untracked.txt
claude                         # start Claude Code in /tmp/mr-sandbox
```

Inside that session:

1. `/multi-review:doctor` reports Git, Python, Codex and the Gemini subagent state per provider, without sending data.
2. `/multi-review:review gpt`, then answer **no** at the consent question. Expect: the exact diff of `calc.py` with its byte count and SHA-256, a risk warning, no provider call, and the snapshot deleted. `untracked.txt` must not appear. Check from another terminal that no `multi-review-snapshot-*` directory remains in `python3 -c "import tempfile;print(tempfile.gettempdir())"`.
3. `/multi-review:review gpt` again and answer **yes**. Expect a GPT review of the same diff. While it waits, the printed `SNAPSHOT_SHA256` should match `shasum -a 256 <SNAPSHOT_PATH>`. Afterwards `git status --short` is unchanged and the snapshot directory is gone. This also exercises the environment allowlist with your real Codex login.
4. `/multi-review:review gemini` and `/multi-review:review all` (consent yes). Expect separate, labelled outputs per provider; none shown to the other; no retries; Gemini output labelled as a summary if it is one.
5. Negative paths (no provider is called): `git checkout calc.py` then `/multi-review:review gpt` must stop with "no tracked changes" and no consent question; run it in a directory that is not a Git repository and expect "not inside a Git work tree".
6. Optional: during step 3 press Esc/Ctrl-C at the provider wait, then check `ps aux | grep -i codex` shows no leftover process.

Pass criteria: all expectations above hold, no file in the sandbox changed, no snapshot directory is left, and no provider was called without a consent answer. Clean up with `rm -rf /tmp/mr-sandbox`. Record the result in `docs/LOCAL_VALIDATION.md` before publishing.

Status (2026-12-06): run and approved by the user, with items 1, 2 and the `all` part of 4 executed. Items 3 (`gpt` alone with consent), `gemini` alone, 5 and 6 were not exercised live. Details are in `docs/LOCAL_VALIDATION.md` under "Final interactive test".

## 3. Publication commands (do not run until step 2 passes and you approve)

```sh
cd /path/to/claude-multi-review
git checkout feat/multi-review-mvp
python3 -m unittest discover -s tests -v
claude plugin validate plugins/multi-review && claude plugin validate .
git status --short && git diff --check            # review the file list; ensure no stray files

# commit (explicit paths, no wildcards)
git add .claude-plugin .github CHANGELOG.md README.md README.pt-BR.md docs plugins tests
git commit -m "feat: release candidate 0.1.0-beta.1" \
  -m "Snapshot capture with hash binding, process hardening, tests, benchmark, docs." \
  -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
git push -u origin feat/multi-review-mvp

# pull request and CI (first real CI run: ubuntu + macOS, Python 3.9 and 3.12)
# PR #1 already exists for this branch (draft): update it, do not create another
gh pr edit 1 --title "multi-review 0.1.0-beta.1" --body-file docs/RELEASE_NOTES_v0.1.0-beta.1.md
gh pr ready 1
gh pr checks 1 --watch                               # all four jobs must pass; fix and re-run if not

# merge (choose one; squash shown), then tag from main
gh pr merge --squash --delete-branch
git checkout main && git pull --ff-only
git tag -a v0.1.0-beta.1 -m "multi-review 0.1.0-beta.1"
git push origin v0.1.0-beta.1
gh release create v0.1.0-beta.1 --prerelease --title "multi-review 0.1.0-beta.1" \
  --notes-file docs/RELEASE_NOTES_v0.1.0-beta.1.md
```

If the repository is private and should become public, that is a separate decision: `gh repo edit --visibility public --accept-visibility-change-consequences`. Review the full commit history first; commit metadata (author names and emails) becomes public.

## 4. After publishing

On a machine or profile without the local marketplace, run the install commands from section 1, restart Claude Code, run `/multi-review:doctor`, then `/multi-review:review gpt --smoke`. Record the outcome (including any failure) in `docs/LOCAL_VALIDATION.md`; until then, GitHub installation remains unvalidated.
