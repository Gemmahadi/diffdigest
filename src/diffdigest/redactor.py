"""Local secret redaction for git diffs.

Scans a diff and replaces recognised credentials with
``[REDACTED:<TYPE>]`` placeholders before the text is sent to any LLM.
Nothing leaves the machine unredacted.
"""

import re
from typing import Tuple

# Order matters: specific token patterns run first, the generic
# ENV_SECRET assignment pattern runs last. ENV_SECRET must skip values
# that are already a ``[REDACTED:...]`` placeholder, otherwise it would
# re-redact the output of an earlier pattern (e.g. a GitHub token that
# was already replaced by ``[REDACTED:GITHUB_TOKEN]`` would become
# ``[REDACTED:ENV_SECRET]``).
SECRET_PATTERNS = [
    (
        "PEM_KEY",
        re.compile(
            r"-----BEGIN [A-Z ]+ PRIVATE KEY-----[\s\S]+?-----END [A-Z ]+ PRIVATE KEY-----"
        ),
    ),
    ("GOOGLE_API_KEY", re.compile(r"\bAIza[0-9A-Za-z\-_]{35}\b")),
    (
        "GITHUB_TOKEN",
        re.compile(
            r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36}\b"
            r"|\bgithub_pat_[A-Za-z0-9_]{22,255}\b"
        ),
    ),
    ("AWS_ACCESS_KEY", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    (
        "BEARER_OR_SK",
        re.compile(r"\b(?:sk-[A-Za-z0-9\-_]{20,}|Bearer\s+[A-Za-z0-9\-_\.]{20,})\b"),
    ),
    (
        "ENV_SECRET",
        re.compile(
            r"(?i)\b([A-Z0-9_]*(?:SECRET|TOKEN|PASSWORD|PASSWD|API_KEY|AUTH_KEY|PRIVATE)[A-Z0-9_]*)"
            r"\s*=\s*(\"[^\"]*\"|'[^']*'|\S+)"
        ),
    ),
]


def redact_diff(diff_text: str) -> Tuple[str, int]:
    """Scrub sensitive credentials from a git diff.

    Returns the redacted text and the number of secrets replaced.
    """
    redacted = diff_text
    total_hits = 0

    for label, pattern in SECRET_PATTERNS:
        if label == "ENV_SECRET":
            def _env_replacer(match: re.Match) -> str:
                nonlocal total_hits
                # The value may be quoted; strip quotes before checking.
                value = match.group(2).strip("\"'")
                if value.startswith("[REDACTED:"):
                    # Already redacted by an earlier, more specific pattern.
                    # Leave it alone and do not count it as a new hit.
                    return match.group(0)
                total_hits += 1
                return f"{match.group(1)}=[REDACTED:{label}]"

            redacted = pattern.sub(_env_replacer, redacted)
        else:
            redacted, count = pattern.subn(f"[REDACTED:{label}]", redacted)
            total_hits += count

    return redacted, total_hits
