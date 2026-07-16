# VHS tape for the kamernet-mcp demo GIF — records a REAL Claude Code session
# driving the kamernet MCP server. Nothing is mocked: the tool call and the
# listings are live from kamernet.nl.
#
# Claude Code has no flag to hide its startup banner/promo (open feature
# request), so we scroll it off screen: a short throwaway turn is sent while
# hidden, which pushes the banner (and the account email) above the viewport
# before the real question is asked on camera.
#
# Prereqs: vhs, Claude Code (`claude`), and the server registered in this repo:
#   claude mcp add kamernet -- uvx kamernet-mcp
# Record from the repo root with:  vhs assets/demo.tape

Output assets/demo.gif

Require claude

Set Shell "bash"
Set FontSize 16
Set Width 1240
Set Height 400
Set Padding 22
Set Theme "Catppuccin Mocha"
Set TypingSpeed 32ms

Hide
Type "claude --model sonnet --allowedTools 'mcp__kamernet__search_listings'"
Enter
Sleep 5s
# Throwaway turn (hidden) that prints ~12 lines, scrolling the entire startup
# banner + Fable promo + account email above the viewport before we go on camera.
Type "print a numbered list of 12 Dutch cities, one per line, nothing else."
Enter
Sleep 8s
Show

Type "find me the 3 newest rooms in Utrecht under 900 euro, at least 14 m2. one line each with street, price and size, then one sentence on which looks best. keep it short."
Sleep 800ms
Enter
Sleep 24s
