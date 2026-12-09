"""Tests for the routing script (summarize_announcements.py)."""

import json
import sys
import urllib.error
from pathlib import Path
from unittest.mock import MagicMock, patch

# Import the module functions
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "routing"))
from summarize_announcements import chat, main


def test_chat_success() -> None:
    """Test successful chat request."""
    mock_response = {"choices": [{"message": {"content": "Test summary"}}]}
    with patch("urllib.request.urlopen") as mock_urlopen:
        mock_response_obj = MagicMock()
        mock_response_obj.__enter__.return_value = mock_response_obj
        mock_response_obj.read.return_value = json.dumps(mock_response).encode()
        mock_response_obj.__exit__.return_value = None
        mock_urlopen.return_value = mock_response_obj

        summary, secs = chat("Test announcement text")
        assert summary == "Test summary"
        assert secs > 0


def test_chat_http_error() -> None:
    """Test chat handles HTTP errors."""
    with patch("urllib.request.urlopen", side_effect=urllib.error.URLError("Connection refused")):
        try:
            chat("Test")
            raise AssertionError("Should have raised")
        except (urllib.error.URLError, TimeoutError, KeyError, ValueError):
            pass  # Expected


def test_chat_timeout() -> None:
    """Test chat handles timeout."""
    with patch("urllib.request.urlopen", side_effect=TimeoutError("timeout")):
        try:
            chat("Test")
            raise AssertionError("Should have raised")
        except (urllib.error.URLError, TimeoutError, KeyError, ValueError):
            pass  # Expected


def test_main_empty_inbox(tmp_path: Path) -> None:
    """Test main with no new announcements."""
    inbox = tmp_path / "announcements"
    inbox.mkdir()
    state = tmp_path / "done.json"
    state.write_text(json.dumps(["old.txt"]))

    import os

    with patch.dict(os.environ, {"ANNOUNCE_INBOX": str(inbox), "ANNOUNCE_STATE": str(state)}):
        result = main()
        assert result == 0


def test_main_new_announcement(tmp_path: Path) -> None:
    """Test main processes new announcement."""
    inbox = tmp_path / "announcements"
    inbox.mkdir()
    (inbox / "test.txt").write_text("Subject: Test\n\nBody here")
    state = tmp_path / "done.json"

    mock_response = {"choices": [{"message": {"content": "Summarised"}}]}
    with patch("urllib.request.urlopen") as mock_urlopen:
        mock_resp = MagicMock()
        mock_resp.__enter__.return_value = mock_resp
        mock_resp.read.return_value = json.dumps(mock_response).encode()
        mock_resp.__exit__.return_value = None
        mock_urlopen.return_value = mock_resp

        import os

        with patch.dict(os.environ, {"ANNOUNCE_INBOX": str(inbox), "ANNOUNCE_STATE": str(state)}):
            result = main()
            assert result == 0
            # State should be updated
            done = json.loads(state.read_text())
            assert "test.txt" in done


def test_main_duplicate_skipped(tmp_path: Path) -> None:
    """Test already-processed files are skipped."""
    inbox = tmp_path / "announcements"
    inbox.mkdir()
    (inbox / "test.txt").write_text("Subject: Test\n\nBody here")
    state = tmp_path / "done.json"
    state.write_text(json.dumps(["test.txt"]))  # Already done

    import os

    with patch.dict(os.environ, {"ANNOUNCE_INBOX": str(inbox), "ANNOUNCE_STATE": str(state)}):
        result = main()
        assert result == 0


def test_main_malformed_input(tmp_path: Path) -> None:
    """Test handles files without Subject line."""
    inbox = tmp_path / "announcements"
    inbox.mkdir()
    (inbox / "no_subject.txt").write_text("Just some text\nNo subject line")
    state = tmp_path / "done.json"

    mock_response = {"choices": [{"message": {"content": "Summarised"}}]}
    with patch("urllib.request.urlopen") as mock_urlopen:
        mock_resp = MagicMock()
        mock_resp.__enter__.return_value = mock_resp
        mock_resp.read.return_value = json.dumps(mock_response).encode()
        mock_resp.__exit__.return_value = None
        mock_urlopen.return_value = mock_resp

        import os

        with patch.dict(os.environ, {"ANNOUNCE_INBOX": str(inbox), "ANNOUNCE_STATE": str(state)}):
            result = main()
            assert result == 0


def test_main_endpoint_down_retry(tmp_path: Path) -> None:
    """Test failed requests don't mark as done (retry next run)."""
    inbox = tmp_path / "announcements"
    inbox.mkdir()
    (inbox / "test.txt").write_text("Subject: Test\n\nBody here")
    state = tmp_path / "done.json"

    with patch("urllib.request.urlopen", side_effect=urllib.error.URLError("Connection refused")):
        import os

        with patch.dict(os.environ, {"ANNOUNCE_INBOX": str(inbox), "ANNOUNCE_STATE": str(state)}):
            result = main()
            assert result == 0
            # Should NOT be marked done
            done = json.loads(state.read_text()) if state.exists() else []
            assert "test.txt" not in done


def test_chat_json_decode_error() -> None:
    """Test chat handles invalid JSON response."""
    with patch("urllib.request.urlopen") as mock_urlopen:
        mock_resp = MagicMock()
        mock_resp.__enter__.return_value = mock_resp
        mock_resp.read.return_value = b"not json"
        mock_resp.__exit__.return_value = None
        mock_urlopen.return_value = mock_resp

        try:
            chat("Test")
            raise AssertionError("Should have raised")
        except (urllib.error.URLError, TimeoutError, KeyError, ValueError):
            pass  # Expected


def test_chat_missing_choices() -> None:
    """Test chat handles response without choices."""
    mock_response = {"error": "model not found"}
    with patch("urllib.request.urlopen") as mock_urlopen:
        mock_resp = MagicMock()
        mock_resp.__enter__.return_value = mock_resp
        mock_resp.read.return_value = json.dumps(mock_response).encode()
        mock_resp.__exit__.return_value = None
        mock_urlopen.return_value = mock_resp

        try:
            chat("Test")
            raise AssertionError("Should have raised")
        except (urllib.error.URLError, TimeoutError, KeyError, ValueError):
            pass  # Expected
