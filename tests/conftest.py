from __future__ import annotations

from pathlib import Path

import pytest

from kamernet_mcp import config

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture(autouse=True)
def clear_settings_cache():
    """Settings are cached per-process; tests that set env vars need a fresh read."""
    config.get_settings.cache_clear()
    yield
    config.get_settings.cache_clear()


@pytest.fixture
def search_html() -> str:
    return (FIXTURES / "search_utrecht.html").read_text()


@pytest.fixture
def detail_html() -> str:
    return (FIXTURES / "detail_listing.html").read_text()


@pytest.fixture
def fast_client():
    """KamernetClient without the polite inter-request delay (tests only)."""
    from kamernet_mcp.client import KamernetClient

    client = KamernetClient()
    client._delay = 0.0
    return client
