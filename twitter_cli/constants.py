"""Shared constants for twitter-cli."""

import os
import re
import sys

BEARER_TOKEN = (
    "AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs"
    "%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA"
)

# Default Chrome version — updated by _best_chrome_target() at runtime
_DEFAULT_CHROME_VERSION = "133"
_chrome_version = _DEFAULT_CHROME_VERSION  # mutable, set by sync_chrome_version()


# ── Persona alignment ────────────────────────────────────────────────────
# When TWITTER_USER_AGENT is set (the exact UA of the browser that issued
# the session cookies), header generation follows that browser instead of
# the host OS / newest impersonation target, so the request persona matches
# the session's origin. No persona values ship in the repo; they are
# supplied per-installation through the environment.


def _persona_user_agent():
    # type: () -> str
    """Return the TWITTER_USER_AGENT override, or "" when unset."""
    return os.environ.get("TWITTER_USER_AGENT", "").strip()


def _chrome_major_from_ua(ua):
    # type: (str) -> str
    """Extract the Chrome major version from a UA string ("" if absent)."""
    match = re.search(r"Chrome/(\d+)", ua or "")
    return match.group(1) if match else ""


def _platform_from_ua(ua):
    # type: (str) -> str
    """Classify a UA string as 'windows' / 'macos' / 'linux' / ''."""
    if "Windows NT" in ua:
        return "windows"
    if "Macintosh" in ua or "Mac OS X" in ua:
        return "macos"
    if "Linux" in ua or "X11" in ua:
        return "linux"
    return ""


def sync_chrome_version(impersonate_target):
    # type: (str) -> None
    """Sync USER_AGENT / SEC_CH_UA with the actual impersonate target.

    Called once when _get_cffi_session() picks a target (e.g. "chrome136").
    A persona UA (TWITTER_USER_AGENT) wins over the impersonation target:
    the headers must describe the browser that issued the cookies, even
    when curl_cffi only ships a nearby Chrome version for TLS.
    """
    global _chrome_version
    persona_major = _chrome_major_from_ua(_persona_user_agent())
    if persona_major:
        _chrome_version = persona_major
        return
    match = re.search(r"(\d+)", impersonate_target)
    if match:
        _chrome_version = match.group(1)


def get_user_agent():
    # type: () -> str
    persona = _persona_user_agent()
    if persona:
        return persona
    if sys.platform == "darwin":
        platform = "Macintosh; Intel Mac OS X 10_15_7"
    elif sys.platform.startswith("win"):
        platform = "Windows NT 10.0; Win64; x64"
    else:
        platform = "X11; Linux x86_64"
    return (
        "Mozilla/5.0 (%s) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/%s.0.0.0 Safari/537.36" % (platform, _chrome_version)
    )


def get_sec_ch_ua():
    # type: () -> str
    return '"Chromium";v="%s", "Not(A:Brand";v="99", "Google Chrome";v="%s"' % (
        _chrome_version, _chrome_version,
    )


def get_sec_ch_ua_full_version():
    # type: () -> str
    return '"%s.0.0.0"' % _chrome_version


def get_sec_ch_ua_full_version_list():
    # type: () -> str
    return '"Google Chrome";v="%s.0.0.0", "Chromium";v="%s.0.0.0", "Not.A/Brand";v="99.0.0.0"' % (
        _chrome_version, _chrome_version,
    )


def _get_locale_tag():
    # type: () -> str
    raw = (
        os.environ.get("LC_ALL")
        or os.environ.get("LC_MESSAGES")
        or os.environ.get("LANG")
        or "en_US.UTF-8"
    )
    tag = raw.split(".", 1)[0].replace("_", "-")
    return tag or "en-US"


def get_accept_language():
    # type: () -> str
    override = os.environ.get("TWITTER_ACCEPT_LANGUAGE", "").strip()
    if override:
        return override
    tag = _get_locale_tag()
    language = tag.split("-", 1)[0] or "en"
    return "%s,%s;q=0.9,en;q=0.8" % (tag, language)


def get_twitter_client_language():
    # type: () -> str
    override = os.environ.get("TWITTER_ACCEPT_LANGUAGE", "").strip()
    if override:
        first_tag = override.split(",", 1)[0].strip()
        return first_tag.split("-", 1)[0] or "en"
    return _get_locale_tag().split("-", 1)[0] or "en"


def _effective_platform():
    # type: () -> str
    """Platform to describe in Client Hints: persona UA first, then host OS."""
    persona_platform = _platform_from_ua(_persona_user_agent())
    if persona_platform:
        return persona_platform
    if sys.platform == "darwin":
        return "macos"
    if sys.platform.startswith("win"):
        return "windows"
    return "linux"


def get_sec_ch_ua_platform():
    # type: () -> str
    platform = _effective_platform()
    if platform == "macos":
        return '"macOS"'
    if platform == "windows":
        return '"Windows"'
    return '"Linux"'


def get_sec_ch_ua_arch():
    # type: () -> str
    ua = _persona_user_agent()
    if ua:
        if "ARM64" in ua or "aarch64" in ua:
            return '"arm"'
        if "x86_64" in ua or "Win64" in ua or "x64" in ua:
            return '"x86"'
    machine = (os.uname().machine if hasattr(os, "uname") else "").lower()
    if "arm" in machine or "aarch" in machine:
        return '"arm"'
    if "86" in machine or "amd64" in machine or "x64" in machine:
        return '"x86"'
    return '""'


def get_sec_ch_ua_platform_version():
    # type: () -> str
    platform = _effective_platform()
    if platform == "macos":
        return '"15.0.0"'
    if platform == "windows":
        return '"10.0.0"'
    return '""'


# Static Client Hints
SEC_CH_UA_MOBILE = "?0"
SEC_CH_UA_PLATFORM = get_sec_ch_ua_platform()
SEC_CH_UA_ARCH = get_sec_ch_ua_arch()
SEC_CH_UA_BITNESS = '"64"'
SEC_CH_UA_MODEL = '""'
SEC_CH_UA_PLATFORM_VERSION = get_sec_ch_ua_platform_version()
