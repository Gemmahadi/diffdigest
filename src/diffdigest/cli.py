"""DiffDigest CLI — turn a git diff into a PR description, changelog entry, or commit message."""

import argparse
import subprocess
import sys

from .llm import generate_digest
from .prompts import build_prompt
from .redactor import redact_diff

MAX_DIFF_CHARS = 60_000


def get_git_diff(base: str | None, staged: bool) -> str:
    """Return the git diff for a base ref, staged changes, or the working tree."""
    cmd = ["git", "diff", "--no-color", "--minimal"]
    if base:
        cmd.append(f"{base}...HEAD")
    elif staged:
        cmd.append("--cached")

    # Exclude lockfiles to save tokens.
    cmd.extend(["--", ".", ":(exclude)*.lock", ":(exclude)package-lock.json"])

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"git diff failed: {result.stderr.strip()}")
    return result.stdout


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="diffdigest",
        description="Turn a git diff into a PR description, changelog entry, or commit message.",
    )
    parser.add_argument(
        "--mode",
        choices=["pr", "changelog", "commit"],
        default="pr",
        help="Output format (default: pr)",
    )
    parser.add_argument(
        "--base",
        help="Base git ref to diff against (e.g., main or origin/main). Defaults to staged/working-tree changes.",
    )
    parser.add_argument(
        "--provider",
        choices=["gemini", "openai"],
        help="LLM provider (default: DIFFDIGEST_PROVIDER env or 'gemini')",
    )
    parser.add_argument("--model", help="Override default model name")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print redacted diff and exit without calling any LLM API",
    )

    args = parser.parse_args()

    try:
        raw_diff = get_git_diff(base=args.base, staged=True)
        if not raw_diff.strip() and not args.base:
            # Fallback to unstaged working tree changes if nothing is staged.
            raw_diff = get_git_diff(base=None, staged=False)

        if not raw_diff.strip():
            print("No git changes found to digest.", file=sys.stderr)
            sys.exit(0)

        clean_diff, redacted_count = redact_diff(raw_diff)
        if redacted_count > 0:
            print(
                f"[diffdigest] Redacted {redacted_count} sensitive token(s) locally.",
                file=sys.stderr,
            )

        if len(clean_diff) > MAX_DIFF_CHARS:
            clean_diff = (
                clean_diff[:MAX_DIFF_CHARS]
                + "\n... [DIFF TRUNCATED FOR LENGTH]"
            )

        if args.dry_run:
            print(clean_diff)
            sys.exit(0)

        prompt = build_prompt(clean_diff, args.mode)
        output = generate_digest(prompt, provider=args.provider, model=args.model)
        print(output)

    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
