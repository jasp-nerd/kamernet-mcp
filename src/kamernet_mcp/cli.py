"""Console entry point for `kamernet-mcp` / `uvx kamernet-mcp`."""

from __future__ import annotations

import argparse
import sys

from kamernet_mcp import __version__


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="kamernet-mcp",
        description=(
            "MCP server for Kamernet.nl — search Dutch rooms, studios & apartments "
            "from any MCP client. Runs over stdio; add it to your agent with e.g. "
            "`claude mcp add kamernet -- uvx kamernet-mcp`."
        ),
    )
    parser.add_argument("--version", action="version", version=f"kamernet-mcp {__version__}")
    parser.parse_args(argv)

    if sys.stdin.isatty():
        print(
            "kamernet-mcp is an MCP server and expects to be launched by an MCP "
            "client over stdio.\nAdd it to your agent, e.g.:\n"
            "  claude mcp add kamernet -- uvx kamernet-mcp\n"
            "Waiting for MCP messages on stdin (Ctrl+C to exit)...",
            file=sys.stderr,
        )
    from kamernet_mcp.server import run

    run()


if __name__ == "__main__":
    main()
