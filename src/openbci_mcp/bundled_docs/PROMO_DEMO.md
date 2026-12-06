# Promotion demo — Phase 2 / 2b shot lists

Companion to [FANTASY_FULL_TILT.md](FANTASY_FULL_TILT.md). Record once; link everywhere (README, release notes, Glama).

## Positioning (one line)

**Read your mind** — MCP + dashboard for OpenBCI via BrainFlow; synthetic board when the skullcap is still in shipping.

Terms footnote: *mind within 2 cm of electrodes; Morse optional.*

## 30-second meme cut (punchline first)

| Sec | Visual | Audio/caption |
|-----|--------|----------------|
| 0-3 | You in Ultracortex or obvious fake headset | "EEG-controlled lights." |
| 3-6 | Terminal: band power numbers twitching | "Completely real." |
| 6-10 | Dashboard live trace | Cut to synthetic if no hardware |
| 10-15 | OSC / Resonite / OBS flash (or text "UDP 9000 fired") | "Terms and conditions apply." |
| 15-22 | Freeze on `uv sync` + `start.bat` | Install command full screen |
| 22-30 | URL github.com/sandraschi/openbci-mcp | No voice required |

Run capture helper: `powershell -File scripts/promo/sixty-second-synthetic.ps1`

## 60-second silent demo (problem to artifact)

1. **0-10s** — Browser: disconnected dashboard hero.
2. **10-25s** — Terminal: promo script stages 1-3 (connect synthetic, stream, band power).
3. **25-40s** — Browser: connected + WebSocket trace moving (start backend first).
4. **40-50s** — **Full Dive** page http://127.0.0.1:10758/dive — Enter dive on synthetic prophet, meters move.
5. **50-60s** — End card: ports 10758/10759 + `openbci_fantasy(operation='launch_dive')`.

Backend for dashboard capture:

```powershell
cd D:\Dev\repos\openbci-mcp
uv run openbci-mcp --serve
```

Second terminal: promo script only, or MCP client doing the same steps.

## Phase 1 follow-ups (not blocking the GIF)

- GitHub About: topics `mcp`, `fastmcp`, `openbci`, `eeg`, `brainflow`, `bci`
- Glama listing refresh (`glama.json` carries v0.1.1 feature list)
- Release tag with optional `.mcpb` when pack shim is verified

## Where to post (Phase 3)

One channel per week: OpenBCI forum, neurotech/maker subreddit, Hackaday-style tip — link the GIF, not the tool table.

See fleet [PROMOTION_PLAYBOOK.md](https://github.com/sandraschi/mcp-central-docs/blob/main/patterns/PROMOTION_PLAYBOOK.md) Phase 2b.
