"""Persona alignment: TWITTER_USER_AGENT / TWITTER_IMPERSONATE /
TWITTER_ACCEPT_LANGUAGE make generated headers describe the browser that
issued the session cookies instead of the host OS / newest target."""

from __future__ import annotations

import pytest

from twitter_cli import constants
from twitter_cli.client import _pick_chrome_target

WIN_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/140.0.0.0 Safari/537.36"
)
MAC_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/138.0.0.0 Safari/537.36"
)


@pytest.fixture(autouse=True)
def _reset_chrome_version():
    yield
    constants._chrome_version = constants._DEFAULT_CHROME_VERSION


def test_user_agent_override_returned_verbatim(monkeypatch):
    monkeypatch.setenv("TWITTER_USER_AGENT", WIN_UA)
    assert constants.get_user_agent() == WIN_UA


def test_user_agent_default_without_override(monkeypatch):
    monkeypatch.delenv("TWITTER_USER_AGENT", raising=False)
    ua = constants.get_user_agent()
    assert ua.startswith("Mozilla/5.0")
    assert "Chrome/" in ua


def test_persona_version_wins_over_impersonate_target(monkeypatch):
    monkeypatch.setenv("TWITTER_USER_AGENT", WIN_UA)
    constants.sync_chrome_version("chrome136")
    assert constants._chrome_version == "140"
    assert '"140"' in constants.get_sec_ch_ua()


def test_platform_hints_follow_persona_windows(monkeypatch):
    monkeypatch.setenv("TWITTER_USER_AGENT", WIN_UA)
    assert constants.get_sec_ch_ua_platform() == '"Windows"'
    assert constants.get_sec_ch_ua_platform_version() == '"10.0.0"'
    assert constants.get_sec_ch_ua_arch() == '"x86"'


def test_platform_hints_follow_persona_macos(monkeypatch):
    monkeypatch.setenv("TWITTER_USER_AGENT", MAC_UA)
    assert constants.get_sec_ch_ua_platform() == '"macOS"'
    assert constants.get_sec_ch_ua_platform_version() == '"15.0.0"'


def test_accept_language_override(monkeypatch):
    monkeypatch.setenv("TWITTER_ACCEPT_LANGUAGE", "ja,en-US;q=0.9,en;q=0.8")
    assert constants.get_accept_language() == "ja,en-US;q=0.9,en;q=0.8"
    assert constants.get_twitter_client_language() == "ja"


def test_pick_target_exact_major():
    available = {"chrome136", "chrome133a", "chrome131", "firefox"}
    assert _pick_chrome_target(available, 133) == "chrome133a"


def test_pick_target_highest_lower_major():
    available = {"chrome136", "chrome133a", "chrome131"}
    assert _pick_chrome_target(available, 135) == "chrome133a"
    assert _pick_chrome_target(available, 140) == "chrome136"


def test_pick_target_default_preference():
    available = {"chrome133", "chrome131"}
    assert _pick_chrome_target(available, 0) == "chrome133"


def test_pick_target_empty_fallback():
    assert _pick_chrome_target(set(), 0) == "chrome131"
