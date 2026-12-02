"""Prompt templates for DiffDigest output modes."""

SYSTEM_PROMPT = (
    "You are a senior software engineer reviewing a git diff. "
    "Be concise, concrete, and accurate. Never invent changes not present in the diff. "
    "Ignore [REDACTED:*] placeholders — do not speculate on their values."
)

MODE_INSTRUCTIONS = {
    "pr": (
        "Generate a clean GitHub Pull Request description in Markdown with these exact sections:\n"
        "## Summary\n(2-3 bullet points explaining *why* and *what* changed)\n\n"
        "## Key Changes\n(File-by-file or logical component bullets)\n\n"
        "## Testing & Risk\n(1-2 bullets on what to verify or potential edge cases)"
    ),
    "changelog": (
        "Generate a Keep-a-Changelog formatted entry (using ### Added, ### Changed, "
        "or ### Removed as applicable). Output only the Markdown bullets under the "
        "relevant heading — no extra commentary."
    ),
    "commit": (
        "Generate a single Conventional Commit message (e.g., feat(auth): add token expiry). "
        "Include a short subject line under 72 characters, a blank line, and up to "
        "3 body bullets explaining the change. "
        "Do not wrap in markdown code fences."
    ),
}


def build_prompt(diff_text: str, mode: str) -> str:
    """Combine the mode instruction with the (redacted) diff."""
    if mode not in MODE_INSTRUCTIONS:
        raise ValueError(f"Unsupported mode: {mode}")
    return f"{MODE_INSTRUCTIONS[mode]}\n\n```diff\n{diff_text}\n```"
