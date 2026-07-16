# Launch & promotion checklist

Everything code-side is automated; these are the steps that need a human (account
ownership, submissions, posts). Ordered by leverage.

## 1. Release pipeline (one-time setup)

- [x] Published `0.1.0` to PyPI (done from the dev machine).
- [ ] **Rotate the PyPI token** used for the first publish and switch to Trusted
      Publishing: pypi.org → project `kamernet-mcp` → Settings → Publishing →
      add GitHub publisher (`jasp-nerd/kamernet-mcp`, workflow `publish-pypi.yml`,
      environment `release`). Then delete the token entirely.
- [ ] GitHub → Settings → Environments → create `release` (used by publish-pypi.yml).
- [ ] Future releases: bump version in `pyproject.toml`, `src/kamernet_mcp/__init__.py`
      and `server.json`, tag `vX.Y.Z`, create a GitHub Release → PyPI + MCP Registry
      publish automatically.

## 2. Official MCP Registry (highest-leverage single action)

Smithery, Glama, PulseMCP and mcp.so all ingest from it.

- [ ] Run the "Publish to MCP Registry" workflow (Actions tab → workflow_dispatch),
      or locally: `mcp-publisher login github` + `mcp-publisher publish`.
      The README already contains the required `<!-- mcp-name: io.github.jasp-nerd/kamernet-mcp -->` marker.

## 3. Repo polish (5 minutes in GitHub settings)

- [ ] Settings → Social preview → upload `assets/social-preview.png` (1280×640).
- [ ] Settings → enable "Private vulnerability reporting" (SECURITY.md links to it).
- [ ] Confirm secret scanning + push protection are on.

## 4. Directory submissions

- [ ] PR to [punkpeye/awesome-mcp-servers](https://github.com/punkpeye/awesome-mcp-servers)
      (one line, category "Search" or "Travel/Location"; auto-propagates to mirror sites).
- [ ] [mcpservers.org/submit](https://mcpservers.org/submit) — free form.
- [ ] [mcp.so](https://mcp.so) — Submit button / GitHub issue.

## 5. Demo GIF (big conversion boost for the README)

- [ ] Record a 20–30s clip of Claude Code answering "find me a room in Utrecht
      under €900" via kamernet-mcp. Best tool: [VHS](https://github.com/charmbracelet/vhs)
      or a plain screen recording → GIF. Add under the Quickstart heading in both READMEs.

## 6. Announcements (demo-led, honest scope, be present in comments)

- [ ] **r/mcp** — "I built an MCP server for Kamernet (Dutch housing search)" + GIF.
- [ ] **r/ClaudeAI** — same, angle: "my agent house-hunts for me".
- [ ] Consider Dutch channels: r/Netherlands / r/studyinthenetherlands threads about
      housing (only where genuinely on-topic — the audience that actually needs this),
      student Discord/WhatsApp groups.
- [ ] **Show HN** — title: `Show HN: Kamernet-MCP – let AI agents search Dutch rental housing`.
      One post, no reposting; answer every comment in the first 2 hours.

## 7. SEO already baked in (nothing to do, just don't undo it)

- Repo description leads with keywords; 20 topics set; keyword-rich but honest README
  intro; bilingual README for the Dutch audience; `<picture>` banner renders in both
  themes; PyPI keywords + classifiers set.
