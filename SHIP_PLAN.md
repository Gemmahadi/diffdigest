# DiffDigest Ship Plan (December 2026)

Track: **Swytchcode Open-Source Startup Track** (Holiday Hacks, Dec 1–31, 2026; closes Jan 1, 2027, 11:30 WIB).
License: **MIT**.

## Week 1: Dec 2 – Dec 8, 2026 — Core CLI, Secret Redactor & Gemini Integration

- **Deliverables:**
  - Create public GitHub repository with `LICENSE` (MIT), `.gitignore`, `pyproject.toml`.
  - Implement `src/diffdigest/` (`cli.py`, `redactor.py`, `llm.py`, `prompts.py`).
  - Implement `pytest` unit tests in `tests/test_redactor.py` covering GitHub token, Google API key, AWS key, PEM key, ENV_SECRET, and clean-diff pass-through — plus a regression test that already-redacted placeholders are never re-redacted.
  - Verify end-to-end `diffdigest --mode pr|changelog|commit` and `--dry-run` against a real sample diff.
- **Done Criteria:**
  - `pytest` passes with 0 failures.
  - Running `diffdigest --dry-run` redacts all test secrets and exits `0`.
  - Running `diffdigest --mode pr` on a real sample diff outputs a structured PR description.

## Week 2: Dec 9 – Dec 15, 2026 — Composite GitHub Action & Smart Diff Handling

- **Deliverables:**
  - Add `action.yml` and `.github/workflows/dogfood.yml` so PRs on the repo automatically get a DiffDigest comment.
  - Add file prioritization before truncation when diffs exceed `MAX_DIFF_CHARS` (60,000), prioritizing `src/` over tests/docs.
  - Tag release `v0.1.0` on GitHub.
- **Done Criteria:**
  - A test pull request triggers `.github/workflows/dogfood.yml` and posts a PR comment.
  - Oversized diffs truncate cleanly with an explicit `[DIFF TRUNCATED FOR LENGTH]` marker.

## Week 3: Dec 16 – Dec 22, 2026 — PyPI Publishing, `--copy` & Ignore Rules

- **Deliverables:**
  - Build wheel/sdist (`python -m build`) and publish `diffdigest` to PyPI (`pip install diffdigest` / `uvx diffdigest`).
  - Add `--copy` flag to copy output to clipboard when available (with graceful fallback).
  - Add `.diffdigestignore` support (fnmatch/path patterns) in addition to default lockfile exclusions.
- **Done Criteria:**
  - Fresh environment installs via `pip install diffdigest` (or `uvx diffdigest`).
  - Patterns in `.diffdigestignore` are excluded from the extracted diff.

## Week 4: Dec 23 – Dec 31, 2026 — Polish, Demo & Luma Submission

- **Deliverables:**
  - Record a 60-second terminal + GitHub PR demo showing `--dry-run` secret redaction and a real PR summary.
  - Finalize `README.md` with accurate CLI flags, action inputs, and troubleshooting.
  - Publish launch post/thread and submit repository + demo link on Luma before Jan 1, 2027, 11:30 WIB.
- **Done Criteria:**
  - All quickstart commands in `README.md` execute cleanly from a clean clone.
  - Luma submission is completed and verified with a buffer of at least 12 hours before the deadline.
