# Changelog

## 0.1.2 — 2026-12-06 (Full Dive)

- **Docs:** `FULL_DIVE_NORTH_STAR.md` (hype vs papers, gearhead paths) and `FULL_DIVE_IMPLICATIONS.md` (essay on society/ethics when real Full Dive exists; no death-game trope). Help API, `openbci_help`, web Help + `/help?doc=…` deep links from `/dive`.
- **Full Dive UI** at `/dive`: persona cards, pit-lane telemetry meters (CALM/FOCUS/HYPE), helmet ring from live WebSocket bands.
- **`openbci_fantasy`** MCP tool: `list_personas`, `get_session`, `set_session`, `launch_dive` (synthetic fallback when Cyton/Galea absent).
- REST: `/api/fantasy/personas`, `/api/fantasy/session`, `/api/fantasy/launch`; resource `openbci://fantasy/session` (persisted in `~/.openbci-mcp/persona.json`).
- `/api/status` now includes `fantasy` session and `last_band_power` (feeds `fusion_host_loop.py`).

## 0.1.1 — 2026-12-05 (fantasy + promotion)

- Capabilities schema v2: modalities, electrode systems, fantasy personas, LSL/arXiv integration hints (`board_catalog.py`, `openbci://boards/capabilities`).
- Docs: FANTASY_FULL_TILT, FIRST_CYTON_SESSION, LSL_CLASSIFIER_GLUE, SENSOR_CAPABILITIES, PROMO_DEMO; Help API + `openbci_help` ops `fantasy`, `cyton_checklist`, `capabilities_guide`.
- Example: `scripts/examples/fusion_host_loop.py`, recordable `scripts/promo/sixty_second_synthetic.py`.

## 0.1.0 — 2026-10-10 (assfix)

- Security: CORS `allow_origins=["*"]` replaced with explicit origins + Tailnet/LAN regex + Tauri schemes; bare `/mcp` path rewrite middleware.
- Issue #1: new `openbci://boards/capabilities` MCP resource (board id, channels, transport, units, rate) + documented OSC trigger timing (fixed 10 Hz hop, `hold_seconds` gating).
- New `openbci_shutdown` MCP tool + `POST /api/shutdown` (fleet launcher contract); new `GET /api/capabilities`, `GET /api/v1/diagnostics`, `GET /api/skills`, `GET /api/llm/discover` alias; `/health` now returns `status: ok`.
- All tools: `## Return Format` + `## Examples` docstrings, `message` key in every response, `logger.exception` in error paths; removed dead `transport.py` (`run_http_async` path).
- Prompts: `openbci-quickstart`, `openbci-osc-recipe`.
- Webapp: same-origin `/api` by default (absolute backend URL only behind Tauri gate); Tauri `frontendDist` fixed to `../web_sota/dist`; CSP covers 10758/10759; `@tauri-apps/api` dependency; onboarding cue under dashboard hero.
- Meta: `docs/ONBOARDING.md`, `CLAUDE.md`, `.cursorrules`/`.windsurfrules`/copilot instructions, Claude Code + OpenCode + Antigravity skills, `.pre-commit-config.yaml` + Biome hook, `.gitattributes`, `.mcpbignore`, `mcpb-pack` shim, Windows CI (`ci.yml`), `pyrightconfig.json`, coverage gate (>=40), refreshed `glama.json`/`llms.txt`/`llms-full.txt`, expanded domain skill.
- Prior-session backlog landed: `\\?\`-prefix strip (backend.rs), FleetStartMode BOM/SkipRestart/console titles, web_sota launcher migration, `.bak` dross cleanup.
