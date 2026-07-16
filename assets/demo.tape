# VHS tape for the kamernet-mcp demo GIF.
# Record with: vhs assets/demo.tape   (run from the repo root)
# Requires: vhs (charm.sh), and `uv sync` already done.
#
# The install line below is a shell comment on purpose: it displays the
# command without executing it, so recording never touches your real Claude
# config or leaks your home path into the GIF.

Output assets/demo.gif

Set Shell "bash"
Set FontSize 18
Set Width 1100
Set Height 700
Set Padding 24
Set Theme "Catppuccin Mocha"
Set TypingSpeed 40ms
Set PlaybackSpeed 1.0

Type "# 1. add it to your agent, once:  claude mcp add kamernet -- uvx kamernet-mcp"
Sleep 500ms
Enter
Sleep 1200ms
Type "# 2. then just ask for rooms. here's the live data your agent receives:"
Sleep 400ms
Enter
Sleep 400ms

Type "uv run python scripts/demo.py"
Sleep 400ms
Enter

# Let the live searches complete and stay on screen to read.
Sleep 10s
Sleep 4s
