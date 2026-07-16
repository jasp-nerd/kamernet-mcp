"""Authenticated Kamernet actions (experimental, opt-in).

Requires KAMERNET_EMAIL / KAMERNET_PASSWORD and the `auth` extra
(`pip install "kamernet-mcp[auth]"` plus `playwright install chromium`).

Messaging landlords additionally requires a paid Kamernet premium account.
Automated replies can get an account banned — these tools are rate-capped
and clearly labeled. Use at your own risk.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from platformdirs import user_data_dir

from kamernet_mcp.config import get_settings

SIGNIN_URL = "https://kamernet.nl/oauth/signin"
CONVERSATION_URL = "https://kamernet.nl/en/start-conversation/{listing_id}"
# Marker present in page HTML only when logged OUT (the "Inloggen" button).
LOGGED_OUT_MARKER = ">Inloggen<"


class AuthError(Exception):
    """Raised when login or an authenticated action fails."""


class AuthNotAvailableError(AuthError):
    """Raised when playwright or credentials are missing."""


def cookie_cache_path() -> Path:
    return Path(user_data_dir("kamernet-mcp")) / "storage_state.json"


def _load_playwright() -> Any:
    try:
        from playwright.async_api import async_playwright
    except ImportError as exc:
        raise AuthNotAvailableError(
            "Playwright is not installed. Authenticated tools need the optional "
            'extra: install with `pip install "kamernet-mcp[auth]"` (or '
            "`uvx --with 'kamernet-mcp[auth]' kamernet-mcp`) and then run "
            "`playwright install chromium`."
        ) from exc
    return async_playwright


@dataclass
class ReplyResult:
    listing_id: int
    sent: bool
    detail: str


class KamernetSession:
    """Browser-backed authenticated session with persisted cookies."""

    def __init__(self) -> None:
        settings = get_settings()
        if not settings.auth_configured:
            raise AuthNotAvailableError(
                "Set KAMERNET_EMAIL and KAMERNET_PASSWORD to enable authenticated tools."
            )
        self._email = settings.email or ""
        self._password = settings.password.get_secret_value() if settings.password else ""
        self._replies_sent = 0
        self._max_replies = settings.max_replies_per_session

    # The browser-driven paths below need a real Chromium + live kamernet.nl,
    # so they are exercised manually rather than in CI.
    async def _new_context(self, playwright: Any) -> tuple[Any, Any]:  # pragma: no cover
        browser = await playwright.chromium.launch(headless=True)
        state = cookie_cache_path()
        context = await browser.new_context(
            storage_state=str(state) if state.exists() else None,
        )
        return browser, context

    async def _ensure_logged_in(self, context: Any) -> None:  # pragma: no cover
        page = await context.new_page()
        try:
            await page.goto("https://kamernet.nl", wait_until="domcontentloaded")
            content = await page.content()
            if LOGGED_OUT_MARKER not in content:
                return  # cookie session still valid
            await page.goto(SIGNIN_URL, wait_until="domcontentloaded")
            await page.fill("#email", self._email)
            await page.fill("#password", self._password)
            await page.keyboard.press("Enter")
            await page.wait_for_load_state("networkidle")
            content = await page.content()
            if "form-error" in content and "Inloggen" in content:
                raise AuthError("Kamernet rejected the credentials (login form error).")
            if LOGGED_OUT_MARKER in content:
                raise AuthError(
                    "Login did not complete — Kamernet may have changed its sign-in "
                    "form or presented a captcha. Try logging in manually once in a "
                    "regular browser, then retry."
                )
            state = cookie_cache_path()
            state.parent.mkdir(parents=True, exist_ok=True)
            await context.storage_state(path=str(state))
        finally:
            await page.close()

    async def check_status(self) -> dict[str, Any]:  # pragma: no cover
        async_playwright = _load_playwright()
        async with async_playwright() as pw:
            browser, context = await self._new_context(pw)
            try:
                await self._ensure_logged_in(context)
                return {
                    "logged_in": True,
                    "email": self._email,
                    "cookie_cache": str(cookie_cache_path()),
                    "replies_sent_this_session": self._replies_sent,
                    "replies_remaining_this_session": self._max_replies - self._replies_sent,
                }
            finally:
                await browser.close()

    async def reply_to_listing(
        self,
        listing_id: int,
        message: str,
        applicant: dict[str, Any] | None = None,
    ) -> ReplyResult:
        if self._replies_sent >= self._max_replies:
            raise AuthError(
                f"Reply cap reached ({self._max_replies} per session). Restart the "
                "server to reset, or raise KAMERNET_MAX_REPLIES_PER_SESSION. The cap "
                "exists to protect your account from spam bans."
            )
        applicant = applicant or {}
        async_playwright = _load_playwright()
        async with async_playwright() as pw:
            browser, context = await self._new_context(pw)
            try:
                await self._ensure_logged_in(context)
                page = await context.new_page()
                await page.goto(
                    CONVERSATION_URL.format(listing_id=listing_id),
                    wait_until="domcontentloaded",
                )
                content = await page.content()
                if "start-conversation" not in page.url and "gesprek" not in page.url:
                    raise AuthError(
                        "Kamernet redirected away from the conversation page. A premium "
                        "account is required to message landlords, or the listing no "
                        "longer accepts replies."
                    )
                if "already" in content.lower() and "sent" in content.lower():
                    return ReplyResult(listing_id, False, "A reply was already sent earlier.")

                await page.fill("#Message", message)
                # Barrier-questions fields — every one is optional on our side;
                # Kamernet only renders the ones the landlord enabled.
                fillers = {
                    "#DateOfBirth": applicant.get("date_of_birth"),
                    "#ExpectedMoveInDate": applicant.get("move_in_date"),
                    "#Languages": applicant.get("languages"),
                    "#PeopleMovingIn": applicant.get("people_moving_in"),
                }
                for selector, value in fillers.items():
                    if value is not None and await page.locator(selector).count():
                        await page.fill(selector, str(value))
                selects = {
                    'select[name="ExpectedTenancyDurationId"]': applicant.get("tenancy_duration"),
                    "#Status": applicant.get("occupation"),
                }
                for selector, value in selects.items():
                    if value is not None and await page.locator(selector).count():
                        await page.select_option(selector, label=str(value))
                submit = page.locator('button:has-text("Send message")')
                if not await submit.count():
                    submit = page.locator('button[onclick*="submitBarrierQuestionsForm"]')
                if not await submit.count():
                    raise AuthError(
                        "Could not find the send button — Kamernet may have changed the "
                        "reply form. Please report this at "
                        "https://github.com/jasp-nerd/kamernet-mcp/issues"
                    )
                await submit.first.click()
                await page.wait_for_load_state("networkidle")
                self._replies_sent += 1
                return ReplyResult(
                    listing_id,
                    True,
                    f"Reply submitted. {self._max_replies - self._replies_sent} replies "
                    "left this session.",
                )
            finally:
                await browser.close()


_session: KamernetSession | None = None


def get_session() -> KamernetSession:
    global _session
    if _session is None:
        _session = KamernetSession()
    return _session
