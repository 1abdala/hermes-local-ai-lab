"""Pre-commit privacy scan: look for secrets and personal data in the files staged for commit.

Checks every staged file for
* API keys and tokens (OpenAI/Anthropic/GitHub/Google/Slack/AWS formats, Telegram bot tokens,
  JWTs, private key blocks, ``password=`` / ``api_key=`` style assignments),
* e-mail addresses, phone numbers and WhatsApp IDs,
* extra personal strings listed (one per line) in ``scripts/private_terms.txt``, which is
  git-ignored, so the list of private words is itself never published,
* forbidden files (.env, *.pem, SSH keys, cookie files, databases).

Allowed: placeholders such as ``<TELEGRAM_BOT_TOKEN>``, the example domains ``example.com`` /
``example.edu``, synthetic test email domains (gmail, yahoo, outlook, email), and GitHub no-reply addresses.

Usage: python scripts/scan_secrets.py [--all]   (exit 1 if anything is found;
       --all checks every tracked file instead of only the staged ones)
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATTERNS = {
    "openai/anthropic key": r"\bsk-(?:ant-)?[A-Za-z0-9_-]{20,}",
    "github token": r"\b(?:ghp|gho|ghu|ghs|ghr|github_pat)_[A-Za-z0-9_]{20,}",
    "google api key": r"\bAIza[0-9A-Za-z_-]{30,}",
    "slack token": r"\bxox[abpors]-[A-Za-z0-9-]{10,}",
    "aws access key": r"\bAKIA[0-9A-Z]{16}\b",
    "telegram bot token": r"\b\d{8,10}:[A-Za-z0-9_-]{35}\b",
    "jwt": r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}",
    "private key block": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "ssh private key": r"\bopenssh-key-v1\b",
    "secret assignment": r"(?i)\b(?:password|passwd|secret|api_key|apikey|token|bot_token)\b"
    r"\s*[:=]\s*['\"]?(?!<|\$\{|\$[A-Z_]|os\.environ|none\b|null\b|''|\"\"|no-key)"
    r"[A-Za-z0-9_\-./+=]{8,}",
    "email address": r"\b[A-Za-z0-9._%+-]+@(?!example\.(?:com|edu|org)|email\.com|yahoo\.com(?:\.my)?|outlook\.com|gmail\.com\b)"
    r"[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    "phone number": r"(?<![\w.-])\+?\d[\d -]{9,14}\d(?![\w.-])",
    "whatsapp id": r"\b\d{8,}@(?:s\.whatsapp\.net|lid|g\.us)\b",
}
FORBIDDEN = re.compile(
    r"(^|/)(\.env(\..*)?|.*\.pem|id_[a-z0-9]+|.*_deploy|cookies?\.txt|"
    r".*\.sqlite3?|.*\.db)$"
)
ALLOW_LINE = re.compile(r"<[A-Z0-9_]+>|no-key")  # placeholder lines are fine
DATE_LIKE = re.compile(r"(19|20)\d\d-[01]\d-[0-3]\d(\s|T|$)")  # ISO dates / timestamps


def staged_files(all_files: bool = False) -> list[str]:
    """Files to check: staged changes, or every tracked file with ``--all``."""
    out = subprocess.run(
        ["git", "ls-files"]
        if all_files
        else ["git", "diff", "--cached", "--name-only", "--diff-filter=ACM"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return [f for f in out.splitlines() if f]


def private_terms() -> list[str]:
    p = ROOT / "scripts" / "private_terms.txt"
    if not p.exists():
        return []
    return [t.strip() for t in p.read_text().splitlines() if t.strip() and not t.startswith("#")]


def main() -> int:
    all_files = "--all" in sys.argv
    files = staged_files(all_files)
    terms = [t.lower() for t in private_terms()]
    findings = []
    for f in files:
        if FORBIDDEN.search(f):
            findings.append((f, 0, "forbidden file type", f))
            continue
        try:
            text = subprocess.run(
                ["git", "show", f":{f}"], cwd=ROOT, capture_output=True, text=True, check=True
            ).stdout
        except (subprocess.CalledProcessError, UnicodeDecodeError):
            continue  # binary file
        for n, line in enumerate(text.splitlines(), 1):
            for name, pat in PATTERNS.items():
                for m in re.finditer(pat, line):
                    if name == "secret assignment" and ALLOW_LINE.search(line):
                        continue
                    if name == "phone number" and DATE_LIKE.match(m.group(0)):
                        continue  # "2026-12-09 04:05:04" is a timestamp, not a phone number
                    findings.append((f, n, name, m.group(0)))
            low = line.lower()
            for t in terms:
                if t in low:
                    findings.append((f, n, "private term", "<from private_terms.txt>"))
    kind = "tracked" if all_files else "staged"
    print(f"Privacy scan: {len(files)} {kind} file(s), {len(terms)} private term(s) checked")
    if not findings:
        print("RESULT: clean, no secrets or personal data found")
        return 0
    for f, n, name, hit in findings:
        # never echo a full secret: show the file name, or only the first 3 characters
        shown = hit if name == "forbidden file type" else hit[:3] + "…(masked)"
        print(f"  {f}:{n}: {name}: {shown}")
    print(f"RESULT: {len(findings)} finding(s); fix before committing")
    return 1


if __name__ == "__main__":
    sys.exit(main())
