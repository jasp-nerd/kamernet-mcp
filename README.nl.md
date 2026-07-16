<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <img alt="kamernet-mcp: vind Nederlandse kamers, studio's en appartementen vanuit elke AI-agent" src="assets/banner-light.svg" width="800">
</picture>

**MCP-server voor [Kamernet.nl](https://kamernet.nl): zoek Nederlandse kamers, studio's en appartementen vanuit Claude, Cursor, Codex en elke AI-agent.**

[![CI](https://github.com/jasp-nerd/kamernet-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/jasp-nerd/kamernet-mcp/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/kamernet-mcp)](https://pypi.org/project/kamernet-mcp/)
[![Python](https://img.shields.io/pypi/pyversions/kamernet-mcp)](https://pypi.org/project/kamernet-mcp/)
[![Licentie: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

[English](README.md) | **Nederlands**

</div>

---

Een kamer vinden in Nederland is bikkelhard: goede advertenties krijgen 60+ reacties binnen een uur. `kamernet-mcp` brengt Kamernet, het grootste Nederlandse platform voor kamers, studio's en appartementen, rechtstreeks in je AI-agent. Die zoekt met jouw criteria, leest volledige advertenties in het Nederlands en Engels, rangschikt ze op basis van je budget, en vertelt je wanneer er iets nieuws verschijnt.

<div align="center">

![kamernet-mcp doorzoekt Kamernet live](assets/demo.gif)

</div>

```text
Jij:    Zoek een gemeubileerde kamer in Utrecht onder €900, minimaal 15 m², en
        rangschik de top 3 op prijs-kwaliteit voor een werkende die inschrijving nodig heeft.

Agent:  → search_listings(city="Utrecht", max_rent=900, min_size=15, ...)
        → get_listing(...) ×3
        → score-listing prompt
        Dit zijn de top 3, met borg, energielabels en aandachtspunten…
```

## Snel starten

Vereist [uv](https://docs.astral.sh/uv/) (of gewoon `pip`). Eén commando:

```bash
claude mcp add kamernet -- uvx kamernet-mcp
```

Vraag Claude daarna om een kamer voor je te zoeken. Voor andere clients: gebruik een installatieknop of klap jouw client hieronder uit.

[![Installeer in Cursor](https://img.shields.io/badge/Cursor-Installeer_kamernet--mcp-1a1a2e?style=for-the-badge)](https://cursor.com/en/install-mcp?name=kamernet&config=eyJjb21tYW5kIjogInV2eCIsICJhcmdzIjogWyJrYW1lcm5ldC1tY3AiXX0%3D)
[![Installeer in VS Code](https://img.shields.io/badge/VS_Code-Installeer_kamernet--mcp-0098FF?logo=visualstudiocode&logoColor=white&style=for-the-badge)](https://insiders.vscode.dev/redirect/mcp/install?name=kamernet&config=%7B%22command%22%3A%22uvx%22%2C%22args%22%3A%5B%22kamernet-mcp%22%5D%7D)

<details>
<summary><b>Claude Code</b></summary>

```bash
claude mcp add kamernet -- uvx kamernet-mcp
```

Of per project, mee in git, in `.mcp.json`:

```json
{
  "mcpServers": {
    "kamernet": { "command": "uvx", "args": ["kamernet-mcp"] }
  }
}
```

</details>

<details>
<summary><b>Claude Desktop</b></summary>

Voeg toe aan `claude_desktop_config.json` (Settings → Developer → Edit Config):

```json
{
  "mcpServers": {
    "kamernet": { "command": "uvx", "args": ["kamernet-mcp"] }
  }
}
```

</details>

<details>
<summary><b>Cursor</b></summary>

Gebruik de installatieknop hierboven, of voeg toe aan `~/.cursor/mcp.json` (of `.cursor/mcp.json` in een project):

```json
{
  "mcpServers": {
    "kamernet": { "command": "uvx", "args": ["kamernet-mcp"] }
  }
}
```

</details>

<details>
<summary><b>OpenAI Codex</b></summary>

```bash
codex mcp add kamernet -- uvx kamernet-mcp
```

Of voeg toe aan `~/.codex/config.toml`:

```toml
[mcp_servers.kamernet]
command = "uvx"
args = ["kamernet-mcp"]
```

</details>

<details>
<summary><b>OpenCode</b></summary>

Voeg toe aan `opencode.json` (let op: OpenCode gebruikt een `mcp`-sleutel, geen `mcpServers`):

```json
{
  "mcp": {
    "kamernet": {
      "type": "local",
      "command": ["uvx", "kamernet-mcp"],
      "enabled": true
    }
  }
}
```

</details>

<details>
<summary><b>VS Code (Copilot)</b></summary>

Gebruik de installatieknop hierboven, of voeg toe aan `.vscode/mcp.json` (let op: VS Code gebruikt een `servers`-sleutel):

```json
{
  "servers": {
    "kamernet": { "type": "stdio", "command": "uvx", "args": ["kamernet-mcp"] }
  }
}
```

</details>

<details>
<summary><b>Windsurf</b></summary>

Voeg toe aan `~/.codeium/windsurf/mcp_config.json`:

```json
{
  "mcpServers": {
    "kamernet": { "command": "uvx", "args": ["kamernet-mcp"] }
  }
}
```

</details>

<details>
<summary><b>Gemini CLI</b></summary>

Voeg toe aan `~/.gemini/settings.json`:

```json
{
  "mcpServers": {
    "kamernet": { "command": "uvx", "args": ["kamernet-mcp"] }
  }
}
```

</details>

<details>
<summary><b>Zed</b></summary>

Voeg toe aan Zed `settings.json`:

```json
{
  "context_servers": {
    "kamernet": { "command": { "path": "uvx", "args": ["kamernet-mcp"] } }
  }
}
```

</details>

<details>
<summary><b>Zonder uv (gewoon pip)</b></summary>

```bash
pip install kamernet-mcp
```

Gebruik daarna `kamernet-mcp` als commando in elk van bovenstaande configuraties.

</details>

## Tools

| Tool | Wat het doet |
|---|---|
| `search_listings` | Zoek per stad met filters: max. huur (€), min. oppervlakte (m²), straal (km), woningtype (kamer / appartement / studio / antikraak / studentenhuis), sortering, paginering. |
| `get_listing` | Volledige details van één advertentie: tweetalige omschrijving, huur + borg, energielabel, inschrijving mogelijk, verhuurdersstatistieken (reactiepercentage, lid sinds, verificatiebadges), foto's, coördinaten. |
| `get_new_listings` | Stateless monitoring: "wat is er verschenen sinds mijn laatste check?" Zo kan je agent pollen zonder de site te belasten. |
| `account_status`* | Controleer of het ingestelde Kamernet-account kan inloggen. |
| `reply_to_listing`* | **Experimenteel**: stuurt een reactie naar een verhuurder vanuit jouw account, inclusief Kamernets vragenformulier. |

\* Alleen actief wanneer `KAMERNET_EMAIL` / `KAMERNET_PASSWORD` zijn ingesteld; zie [Ingelogde tools](#ingelogde-tools-experimenteel).

Daarnaast is er een `kamernet://filters`-resource met alle geldige filterwaarden, en een `score-listing`-prompt: een gewogen beoordelingsrubriek (prijs, locatie, kwaliteit, privacy, langetermijn-geschiktheid) met tweetalige dealbreaker-detectie ("no internationals" / "geen internationals") waarmee je agent advertenties voor je rangschikt.

## Configuratie

Alles werkt zonder configuratie. Optionele omgevingsvariabelen:

| Variabele | Standaard | Doel |
|---|---|---|
| `KAMERNET_EMAIL` | — | Activeert ingelogde tools. |
| `KAMERNET_PASSWORD` | — | Activeert ingelogde tools. |
| `KAMERNET_REQUEST_DELAY` | `1.0` | Minimaal aantal seconden tussen verzoeken aan kamernet.nl. Waarden onder 1.0 worden genegeerd. |
| `KAMERNET_MAX_REPLIES_PER_SESSION` | `50` | Harde limiet op automatische reacties per serversessie. |
| `KAMERNET_USER_AGENT` | transparante UA | Identificeert deze tool bij Kamernet, met een link naar deze repo. |

## Ingelogde tools (experimenteel)

Zoeken vereist geen account. **Reageren op verhuurders vereist een betaald Kamernet-premiumaccount** (dat is Kamernets betaalmuur, niet de onze) en browserautomatisering:

```bash
uvx --with 'kamernet-mcp[auth]' kamernet-mcp   # of: pip install 'kamernet-mcp[auth]'
playwright install chromium
```

Zet `KAMERNET_EMAIL` en `KAMERNET_PASSWORD` in het `env`-blok van je MCP-client. Cookies worden lokaal bewaard, dus inloggen gebeurt zelden.

> [!WARNING]
> Automatisch reageren is in strijd met de gebruiksvoorwaarden van Kamernet en kan tot een ban van je account leiden. Reacties zijn hard gelimiteerd per sessie. Gebruik het voor berichten die je zelf schreef en goedkeurde voor één specifieke advertentie; een generiek bericht naar 50 verhuurders overspoelt verhuurders en verkleint je eigen kansen. Gebruik op eigen risico.

## Hoe het werkt

Kamernet is een Next.js-site. De CSS-klassenamen veranderen bij elke deploy, en daar zijn de meeste eerdere Kamernet-bots op stukgelopen. Deze server slaat ze over en leest de gestructureerde `__NEXT_DATA__`-JSON die in elke publieke pagina zit: dezelfde data waarmee de site zelf rendert, stabiel gebleven over frontend-redesigns heen.

Beleefdheid wordt in code afgedwongen: een transparante User-Agent met link naar deze repo, minimaal 1 seconde tussen verzoeken, geen endpoints die robots.txt verbiedt, en geen trucs om limieten te omzeilen. PR's die dit afzwakken worden afgewezen.

## Ontwikkelen

```bash
git clone https://github.com/jasp-nerd/kamernet-mcp
cd kamernet-mcp
uv sync --all-extras
uv run pytest          # 40+ tests, geen netwerk nodig
uv run ruff check .
```

Tests draaien tegen gesaneerde snapshots van echte Kamernet-pagina's (`tests/fixtures/`) plus FastMCP's in-memory client, en doorlopen zo het volledige MCP-protocol zonder browser of netwerk. Zie [CONTRIBUTING.md](CONTRIBUTING.md).

Interactief debuggen met de MCP Inspector:

```bash
npx @modelcontextprotocol/inspector uv run kamernet-mcp
```

## Disclaimer

Dit is een onofficiële tool voor persoonlijk gebruik. Deze is **op geen enkele manier verbonden aan, goedgekeurd door of gelieerd aan Kamernet B.V.**

- Bedoeld voor **persoonlijk, niet-commercieel gebruik** (zelf een woning vinden). Het grootschalig scrapen van persoonsgegevens kan de AVG schenden; de [Autoriteit Persoonsgegevens](https://www.autoriteitpersoonsgegevens.nl/) heeft hierover richtlijnen gepubliceerd. Verzamel, herpubliceer of verspreid geen advertentiedata.
- Je bent zelf verantwoordelijk voor naleving van de [gebruiksvoorwaarden van Kamernet](https://kamernet.nl/algemene-voorwaarden) en de geldende wetgeving.
- Advertentiedata kan onjuist of verouderd zijn. Controleer op kamernet.nl voordat je iets beslist, en maak nooit borg over voordat je de kamer hebt bezichtigd.

## Licentie

[MIT](LICENSE) © 2026 jasp-nerd

<!-- mcp-name: io.github.jasp-nerd/kamernet-mcp -->
