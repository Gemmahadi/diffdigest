# DiffDigest

Turn any `git diff` into a clear PR description, Keep-a-Changelog entry, or Conventional Commit message — with local secret redaction before anything leaves your machine.

Built for the **Swytchcode Open-Source Startup Track** (Holiday Hacks, Dec 2026).

## Why DiffDigest?

- **Privacy-First:** Strips API keys, bearer tokens, private keys, and `.env` secrets locally. Nothing sensitive is ever sent to an LLM.
- **Zero Infrastructure:** No backend, no database, no SaaS login. Bring your own API key.
- **CLI + GitHub Action:** Use it in your terminal before committing, or drop it into a workflow to auto-draft PR summaries.

## Quickstart (CLI)

```bash
pip install diffdigest
export GEMINI_API_KEY="your-key-here"

# Generate a Conventional Commit from staged changes
git add .
diffdigest --mode commit

# Generate a PR description comparing current branch to main
diffdigest --base main --mode pr

# Preview redacted diff without calling any LLM
diffdigest --dry-run
```

## Using an OpenAI-Compatible Fallback (e.g., Local Ollama or OpenRouter)

```bash
export DIFFDIGEST_PROVIDER="openai"
export OPENAI_API_KEY="your-key-here"
export OPENAI_BASE_URL="http://localhost:11434/v1"
export DIFFDIGEST_MODEL="qwen2.5-coder:7b"

diffdigest --mode pr
```

## GitHub Action Usage

Add `.github/workflows/pr-digest.yml` to automatically comment a drafted PR summary on every pull request:

```yaml
name: Auto PR Summary
on:
  pull_request:
    types: [opened, synchronize]

permissions:
  contents: read
  pull-requests: write

jobs:
  summarize:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      - uses: your-username/diffdigest@v0.1.0
        with:
          gemini_api_key: ${{ secrets.GEMINI_API_KEY }}
          mode: pr
```

## Security & Secret Redaction

Before leaving your machine, `diffdigest` scans diffs and replaces matches with `[REDACTED:<TYPE>]`:

- AWS Access Keys & Google API Keys (`AIza...`)
- GitHub Personal Access Tokens (`ghp_...`, `github_pat_...`)
- Generic `sk-...` / Bearer tokens and PEM private key blocks
- High-entropy assignments on sensitive variable names (`SECRET`, `TOKEN`, `PASSWORD`, `API_KEY`)

## License

MIT © 2026 GEMMA WORKS
