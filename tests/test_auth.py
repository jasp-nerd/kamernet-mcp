"""Auth-layer unit tests. No real browser, no real login."""

import pytest

from kamernet_mcp import config
from kamernet_mcp.auth import (
    AuthError,
    AuthNotAvailableError,
    KamernetSession,
    cookie_cache_path,
)


def test_session_requires_credentials(monkeypatch):
    monkeypatch.delenv("KAMERNET_EMAIL", raising=False)
    monkeypatch.delenv("KAMERNET_PASSWORD", raising=False)
    config.get_settings.cache_clear()
    with pytest.raises(AuthNotAvailableError, match="KAMERNET_EMAIL"):
        KamernetSession()


def _session(monkeypatch) -> KamernetSession:
    monkeypatch.setenv("KAMERNET_EMAIL", "test@example.com")
    monkeypatch.setenv("KAMERNET_PASSWORD", "secret")
    config.get_settings.cache_clear()
    return KamernetSession()


async def test_reply_cap_blocks_spam(monkeypatch):
    session = _session(monkeypatch)
    session._replies_sent = session._max_replies
    with pytest.raises(AuthError, match="Reply cap reached"):
        await session.reply_to_listing(123, "A perfectly reasonable message to a landlord.")


def test_reply_cap_configurable(monkeypatch):
    monkeypatch.setenv("KAMERNET_MAX_REPLIES_PER_SESSION", "5")
    session = _session(monkeypatch)
    assert session._max_replies == 5


def test_cookie_cache_is_user_scoped():
    path = cookie_cache_path()
    assert path.name == "storage_state.json"
    assert "kamernet-mcp" in str(path)


def test_password_never_reprs(monkeypatch):
    monkeypatch.setenv("KAMERNET_EMAIL", "test@example.com")
    monkeypatch.setenv("KAMERNET_PASSWORD", "super-secret-value")
    config.get_settings.cache_clear()
    settings = config.get_settings()
    assert "super-secret-value" not in repr(settings)
    assert "super-secret-value" not in str(settings.password)
