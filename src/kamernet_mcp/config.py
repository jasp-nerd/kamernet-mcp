"""Runtime configuration via environment variables (prefix: KAMERNET_)."""

from __future__ import annotations

from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

from kamernet_mcp import __version__

DEFAULT_USER_AGENT = f"kamernet-mcp/{__version__} (+https://github.com/jasp-nerd/kamernet-mcp)"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="KAMERNET_", extra="ignore")

    email: str | None = None
    password: SecretStr | None = None
    user_agent: str = DEFAULT_USER_AGENT
    # Minimum delay between consecutive requests to kamernet.nl, in seconds.
    # Lowering this below 1.0 is unsupported; be polite.
    request_delay: float = 1.0
    timeout: float = 30.0
    # Hard cap on reply_to_listing calls per server process, to prevent
    # an agent loop from spamming landlords.
    max_replies_per_session: int = 50

    @property
    def auth_configured(self) -> bool:
        return bool(self.email and self.password)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
