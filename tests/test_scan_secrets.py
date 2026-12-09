"""The privacy scan must catch planted leaks, allow placeholders, and never echo full values."""

import re
import subprocess
import sys
from pathlib import Path

import pytest

SCAN = Path(__file__).resolve().parents[1] / "scripts" / "scan_secrets.py"


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "scan_secrets.py").write_text(SCAN.read_text())
    (tmp_path / "scripts" / "private_terms.txt").write_text("Fictional Matric B099999999\n")
    _git(tmp_path, "init", "-q")
    return tmp_path


def _scan(repo: Path, name: str, text: str) -> subprocess.CompletedProcess:
    (repo / name).write_text(text)
    _git(repo, "add", name)
    return subprocess.run(
        [sys.executable, "scripts/scan_secrets.py"], cwd=repo, capture_output=True, text=True
    )


def test_catches_planted_leaks_and_masks_them(repo: Path) -> None:
    # fake values are assembled at runtime so this test file itself passes the scan
    fake_token = "1234567890:" + "A" * 35
    fake_mail = "someone" + "@" + "realmail.com"
    fake_phone = "+60 12-" + "345 6789"
    r = _scan(
        repo,
        "leak.txt",
        f"TELEGRAM_BOT_TOKEN={fake_token}\nmail: {fake_mail}\ncall {fake_phone}\n"
        "id fictional matric b099999999\n",
    )
    assert r.returncode == 1
    for kind in ("telegram bot token", "email address", "phone number", "private term"):
        assert kind in r.stdout
    assert fake_token not in r.stdout and "realmail" not in r.stdout
    assert not re.search(r"345 6789", r.stdout)


def test_placeholders_and_example_domains_pass(repo: Path) -> None:
    r = _scan(
        repo,
        "ok.md",
        "token: <TELEGRAM_BOT_TOKEN>\nstudent@example.edu\napi_key = os.environ['KEY']\n",
    )
    assert r.returncode == 0, r.stdout


def test_timestamps_are_not_phone_numbers(repo: Path) -> None:
    r = _scan(repo, "meta.json", '{"finished": "2026-12-09 04:05:04 UTC"}\n')
    assert r.returncode == 0, r.stdout


def test_env_file_is_forbidden(repo: Path) -> None:
    r = _scan(repo, ".env", "X=1\n")
    assert r.returncode == 1 and "forbidden file type" in r.stdout
