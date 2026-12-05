# Fantasy full tilt — skullcap opera, honest substrate

**Fleet tier:** `openbci-mcp` is a *fantasy* repo in the scorecard sense: optional EEG hardware, ~0 daily users, maximum documentation charisma. **The code is not fake.** Synthetic board proves the pipeline; Cyton/Galea paths are real BrainFlow. The fantasy is the *promise* we sell on GitHub: you will look like a pit-lane telemetry deity while your MCP agent negotiates with your frontal lobe.

Read the terms aloud before every demo:

> We read your mind. *Terms and conditions:* mind must be within 2 cm of electrodes; thoughts must be encoded in Morse, mu rhythm, or theatrical commitment.

Laugh with the niche, not at the person wearing gel in their hair.

## Choose your persona (all in `openbci://boards/capabilities`)

| Persona | Board | Look | Punchline |
|---------|-------|------|-----------|
| **pit_lane_oracle** | Cyton + Ultracortex Mark IV | Cyan LED spine, hip pack, fan on alpha | "Lap time is a band-power problem." |
| **galea_neon_director** | Galea / Neon | Untethered multimodal supervillain | "One headset, six modalities, zero excuses for misaligned timestamps." |
| **synthetic_prophet** | Synthetic | Full cosplay, zero COM ports | "Indistinguishable from magic until someone asks for impedance checks." |

Pick a persona, then run the honest checklist in [FIRST_CYTON_SESSION.md](FIRST_CYTON_SESSION.md) when metal arrives.

## Act I — Pit lane telemetry (Cyton + cap)

1. **Mount:** Ultracortex Mark IV or 4ch helmet strip — see [WEARABLE_STYLING.md](WEARABLE_STYLING.md). Matte black, braided spine cable, strain relief at shoulders. You are not sick; you are instrumented.
2. **Acquire:** `openbci_board` connect cyton, stream start, dashboard on :10758. Hero shot: live trace + band bars.
3. **Perform:** `openbci_trigger` rules: beta rises, OSC `/bci/pit/focus` bumps helmet ring; alpha rises, fan overlay says BREATHE.
4. **Optional fist politics:** EMG cuff gates EEG so idle jaw noise does not fire VRChat emotes — [HYBRID_EMG_EEG.md](HYBRID_EMG_EEG.md).

**Not realistic (stated loud):** invisible lab-grade SNR inside a soaked aero helmet at 200 watts. We document the tradeoff; we do not gaslight.

## Act II — Galea Neon director (money villain arc)

Galea is the 2025+ multimodal lane: EEG, EOG, EMG, EDA, PPG, IMU; Galea Neon adds Pupil eye tracking per vendor integration. The repo lists `board_key=galea` and modalities in the capabilities resource; channel counts stay `null` until `status` after connect — we do not invent firmware shapes.

Demo narrative:

```
Gaze on flicker target -> OSC /bci/galea/attention
EDA spike            -> stage fog (if you must)
EEG beta             -> cursor gain (classifier lives OFF server)
```

Wire multicast/LSL per [LSL_CLASSIFIER_GLUE.md](LSL_CLASSIFIER_GLUE.md). Eye data stays on Pupil's stack; fusion happens on the host clock.

## Act III — Synthetic prophet (no hardware tour)

For meetups, GIFs, and GitHub greybeards who will not read 400 lines of README:

1. `openbci_board(operation='probe', board_key='synthetic')`
2. Connect, stream, `band_power`, `fire_test` OSC
3. Meme caption: "EEG controlled lights" (lights optional; UDP packet is the proof)

30 seconds, punchline first, install command last frame — per fleet promotion playbook Phase 2b.

## OSC bus as stage lighting

Default `127.0.0.1:9000`. Pair with osc-mcp, Resonite, TouchDesigner, OBS. Trigger hop is **10 Hz**, not sample-locked — see [OSC_INTEGRATION.md](OSC_INTEGRATION.md). The audience sees smooth light changes; you know it is hold_seconds gating. That is show business.

## What stays outside the server (on purpose)

| Want | Where |
|------|--------|
| P300 speller UI | Your app + markers |
| MI/CSP classifier | Notebook or `scripts/examples/fusion_host_loop.py` pattern |
| LSL outlet | Host bridge, not embedded pylsl in MCP |
| EMG wristband SDK | External bridge to second OSC port |

The MCP server is the **pit crew**, not the race engineer's PhD thesis.

## Science bookmarks (real papers, real links)

Listed in capabilities `integration.recommended_papers`:

- Galea DHM framework — [arXiv:2603.10680](https://arxiv.org/abs/2603.10680)
- BrainFlow + LSL P300 — [arXiv:2609.10047](https://arxiv.org/abs/2609.10047)
- OpenBCI 16ch engagement — [arXiv:2610.05178](https://arxiv.org/abs/2610.05178)
- Ganglion electrogastrography — [arXiv:2509.17260](https://arxiv.org/abs/2509.17260)

Cite them in your grant joke footnotes.

## Exit music — honesty footer

- No medical claims. No "replace the mouse Monday."
- Recalibrate MI and P300 like a musician tunes strings.
- Fantasy docs do not add driver features; they route attention to what already works.

When the bit ends, read [SENSOR_CAPABILITIES.md](SENSOR_CAPABILITIES.md) and ship one real CSV export. That is how fantasy repos graduate from tier 0.
