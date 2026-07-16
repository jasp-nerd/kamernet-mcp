"""Authenticated account tools (experimental, opt-in).

Only registered when KAMERNET_EMAIL and KAMERNET_PASSWORD are set.
"""

from __future__ import annotations

from typing import Annotated, Any

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from pydantic import Field

from kamernet_mcp.auth import AuthError, get_session


def register(mcp: FastMCP) -> None:
    @mcp.tool(annotations={"readOnlyHint": True, "openWorldHint": True})
    async def account_status() -> dict[str, Any]:
        """Check whether the configured Kamernet account can log in.

        Verifies the cached session (logging in again if it expired) and reports
        how many automated replies remain in this server session. Requires the
        'auth' extra (playwright) to be installed.
        """
        try:
            return await get_session().check_status()
        except AuthError as exc:
            raise ToolError(str(exc)) from exc

    @mcp.tool(
        annotations={
            "readOnlyHint": False,
            "destructiveHint": True,
            "idempotentHint": False,
            "openWorldHint": True,
        }
    )
    async def reply_to_listing(
        listing_id: Annotated[
            int, Field(description="Numeric listing id from search_listings/get_listing.")
        ],
        message: Annotated[
            str,
            Field(
                description=(
                    "The personal message to send to the landlord. Write it yourself for "
                    "this specific listing — generic copy-paste messages get ignored and "
                    "hurt the user's chances."
                ),
                min_length=30,
            ),
        ],
        date_of_birth: Annotated[
            str | None, Field(description="Applicant date of birth, DD-MM-YYYY.")
        ] = None,
        occupation: Annotated[
            str | None, Field(description="e.g. 'Student' or 'Working professional'.")
        ] = None,
        languages: Annotated[str | None, Field(description="e.g. 'Dutch, English'.")] = None,
        move_in_date: Annotated[
            str | None, Field(description="Expected move-in date, DD-MM-YYYY.")
        ] = None,
        people_moving_in: Annotated[int | None, Field(ge=1, le=10)] = None,
        tenancy_duration: Annotated[
            str | None, Field(description="Expected tenancy duration as shown on Kamernet.")
        ] = None,
    ) -> dict[str, Any]:
        """EXPERIMENTAL: send a reply to a landlord via the user's Kamernet account.

        ⚠️ This SENDS A REAL MESSAGE from the user's account. Only call it when the
        user has explicitly approved this exact listing and message text. Requires a
        paid Kamernet premium account; automated replying violates Kamernet's terms
        and can get the account banned. Replies are hard-capped per session.
        """
        try:
            result = await get_session().reply_to_listing(
                listing_id,
                message,
                applicant={
                    "date_of_birth": date_of_birth,
                    "occupation": occupation,
                    "languages": languages,
                    "move_in_date": move_in_date,
                    "people_moving_in": people_moving_in,
                    "tenancy_duration": tenancy_duration,
                },
            )
        except AuthError as exc:
            raise ToolError(str(exc)) from exc
        return {"listing_id": result.listing_id, "sent": result.sent, "detail": result.detail}
