"""Unit tests for the secret redactor.

Proves secrets never leave the machine: every recognised credential is
replaced by a ``[REDACTED:<TYPE>]`` placeholder before any LLM call, and
an already-redacted placeholder is never re-redacted.
"""

from diffdigest.redactor import redact_diff


def test_redacts_github_token():
    token = "ghp_" + ("a" * 36)
    assert len(token) == 40  # ghp_ (4) + 36 chars
    diff = f"+GITHUB_TOKEN={token}\n"
    cleaned, count = redact_diff(diff)
    assert token not in cleaned
    assert "[REDACTED:GITHUB_TOKEN]" in cleaned
    # ENV_SECRET must skip the placeholder it just created — exactly 1 hit.
    assert count == 1


def test_redacts_google_api_key():
    # Google API keys are AIza + 35 chars = 39 chars total.
    key = "AIza" + "Sy1234567890abcdefghijKLMNOPQRstuvw"
    assert len(key) == 39
    diff = f"+GEMINI_API_KEY={key}\n"
    cleaned, count = redact_diff(diff)
    assert key not in cleaned
    assert "[REDACTED:GOOGLE_API_KEY]" in cleaned
    # ENV_SECRET must skip the placeholder — exactly 1 hit.
    assert count == 1


def test_redacts_aws_access_key():
    aws_key = "AKIA1234567890ABCDEF"
    assert len(aws_key) == 20  # AKIA (4) + 16 chars
    diff = f"+aws_access_key_id = {aws_key}\n"
    cleaned, count = redact_diff(diff)
    assert aws_key not in cleaned
    assert "[REDACTED:AWS_ACCESS_KEY]" in cleaned
    assert count == 1


def test_redacts_pem_private_key():
    pem = (
        "-----BEGIN RSA PRIVATE KEY-----\n"
        "MIIEowIBAAKCAQEAtestkeydata1234567890\n"
        "line2ofkeydata0987654321\n"
        "-----END RSA PRIVATE KEY-----"
    )
    diff = f"+{pem}\n"
    cleaned, count = redact_diff(diff)
    assert "MIIEowIBAAKCAQEAtestkeydata1234567890" not in cleaned
    assert "[REDACTED:PEM_KEY]" in cleaned
    assert count == 1


def test_redacts_env_secret_assignment():
    diff = '+STRIPE_WEBHOOK_SECRET="whsec_super_secret_value_12345"\n'
    cleaned, count = redact_diff(diff)
    assert "whsec_super_secret_value_12345" not in cleaned
    assert "STRIPE_WEBHOOK_SECRET=[REDACTED:ENV_SECRET]" in cleaned
    assert count == 1


def test_clean_diff_passes_through_unchanged():
    diff = (
        "diff --git a/src/math_utils.py b/src/math_utils.py\n"
        "@@ -1,2 +1,3 @@\n"
        " def add(a: int, b: int) -> int:\n"
        "+    # Sum two integers\n"
        "     return a + b\n"
    )
    cleaned, count = redact_diff(diff)
    assert cleaned == diff
    assert count == 0


def test_does_not_reredact_placeholders():
    """Regression test for the ENV_SECRET re-redaction bug.

    A value that is already a ``[REDACTED:...]`` placeholder must be left
    alone by ENV_SECRET (it runs last and would otherwise rewrite it to
    ``[REDACTED:ENV_SECRET]``).
    """
    diff = (
        "+GITHUB_TOKEN=[REDACTED:GITHUB_TOKEN]\n"
        "+GEMINI_API_KEY=[REDACTED:GOOGLE_API_KEY]\n"
    )
    cleaned, count = redact_diff(diff)
    assert cleaned == diff
    assert "[REDACTED:GITHUB_TOKEN]" in cleaned
    assert "[REDACTED:GOOGLE_API_KEY]" in cleaned
    assert "[REDACTED:ENV_SECRET]" not in cleaned
    assert count == 0
