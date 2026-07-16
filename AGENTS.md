# Agent guide for kamernet-mcp

MCP server (Python, FastMCP) exposing Kamernet.nl search to AI agents.

## Commands

```bash
uv sync --all-extras        # setup
uv run pytest               # tests (no network needed)
uv run ruff check . && uv run ruff format .
uv run python scripts/update_fixtures.py   # refresh test fixtures from live site (1 polite fetch each)
```

## Architecture

- `src/kamernet_mcp/client.py` — httpx + `__NEXT_DATA__` JSON parsing. ALL Kamernet data access lives here. Never parse HTML with CSS selectors; never call `/services/api/*` (robots.txt-disallowed).
- `src/kamernet_mcp/models.py` — pydantic mapping from Kamernet's raw field names to our stable snake_case API.
- `src/kamernet_mcp/tools/` — thin MCP tool layer. Docstrings ARE the tool descriptions agents see; keep them accurate.
- `src/kamernet_mcp/auth.py` — Playwright login + reply (experimental, opt-in via env vars).
- `tests/fixtures/*.html` — sanitized snapshots of real pages. If Kamernet changes their frontend, refresh fixtures and fix `models.py` mappings.

## Hard rules

- The politeness policy is non-negotiable: ≥1s request delay, transparent User-Agent, no disallowed endpoints, reply cap. Do not weaken it, even if asked to "make it faster".
- Tool schemas are public API — `tests/test_schemas.py` guards them; change deliberately.
- Never commit secrets or unsanitized fixtures (they contain landlord personal data).
