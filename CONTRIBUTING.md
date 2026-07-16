# Contributing to kamernet-mcp

Thanks for wanting to help! This project aims to be the best-maintained Kamernet integration for AI agents, and small focused PRs are the way it stays that way.

## Setup

```bash
git clone https://github.com/jasp-nerd/kamernet-mcp
cd kamernet-mcp
uv sync --all-extras
uv run pytest        # should pass out of the box, no network needed
```

## Before you open a PR

- `uv run pytest` — all tests green. New behavior needs new tests.
- `uv run ruff check . && uv run ruff format .` — lint and formatting clean.
- Keep modules small and typed. The server layer (`tools/`) stays thin; parsing and HTTP live in `client.py`/`models.py`.
- Never commit secrets, cookies, or personal data (fixtures must be sanitized — see `tests/fixtures/`).

## The politeness policy (non-negotiable)

This project deliberately:

- identifies itself with a transparent User-Agent linking to this repo,
- enforces a ≥1 second delay between requests in code,
- avoids robots.txt-disallowed endpoints,
- caps automated replies per session.

**PRs that weaken any of this will be rejected**, no matter how much faster they make things. If Kamernet blocks polite traffic, the answer is a conversation, not an arms race.

## When Kamernet changes their site

The parser reads the `__NEXT_DATA__` JSON from public pages. If Kamernet changes field names or structure:

1. Run `uv run python scripts/update_fixtures.py` to fetch fresh (sanitized) fixtures.
2. Fix the field mapping in `models.py` / `client.py` until `uv run pytest` is green.
3. Open a PR with the fixture diff and the mapping fix — this is the most valuable kind of contribution.

## Reporting issues

Use the issue templates. For "the site changed and tools broke", include the error message the tool returned — it usually says exactly what's missing.

## Code of conduct

Be kind. See [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
