# Full Dive north star — for gearheads (both meanings)

**Status:** documentation lane only. This repo does not ship NerveGear. It ships BrainFlow, OSC, and honest jokes.

**Audience:** Anyone who treats *Sword Art Online* Full Dive as a compass — SAO gearheads and OpenBCI gearheads alike.

**Companion essays:** [FULL_DIVE_IMPLICATIONS.md](FULL_DIVE_IMPLICATIONS.md) (society when the real thing exists), [FANTASY_FULL_TILT.md](FANTASY_FULL_TILT.md) (how we demo today on `/dive`).

---

## What we mean by "Full Dive"

Split the anime fantasy into engineering subsystems:

| Subsystem | SAO-style ask | Engineering shorthand |
|-----------|---------------|----------------------|
| **Read** | Move by thought alone | High-DoF, low-latency neural decode |
| **Write** | See, hear, touch, balance | Closed-loop stimulation or sensory substitution |
| **Isolation** | Body parked; no vestibular mismatch | Block or synthesize proprioception |
| **Safety** | Logout | Bounded dose, reversible effects, hardware kill switch |

**openbci-mcp today:** scalp EEG read (Cyton/Ganglion/Galea/synthetic), triggers, dashboard, Full Dive UI meters. **Not** write-path neuromodulation. **Logout:** `disconnect()`.

---

## Hype vs papers (2024–2026)

| Claim you see online | What papers tend to show |
|----------------------|---------------------------|
| "Consumer EEG = thought keyboard for VR" | Motor-imagery BCIs often **~7–16 bits/min** information transfer in careful lab paradigms — great for few-class control after training, not full avatars. |
| "fNIRS headset = neural layer for games" | Hemodynamics, **~second-scale** latency; good for slow state, not twitch input. |
| "Ultrasound helmet replaces electrodes" | **tFUS** can nudge perception and sometimes evoke tactile sensations — **neuromodulation**, not pixel-streaming. See [Nat Commun thalamus/LIFU](https://www.nature.com/articles/s41467-025-66832-3), [tFUS sensory review](https://link.springer.com/article/10.1186/s12984-025-01722-9). |
| "fUS BCI is ready through intact skull" | High-quality fUS decoding often needs **acoustic access**; transcranial game-grade BCI is not demonstrated. [Ultrasound BCI review](https://pmc.ncbi.nlm.nih.gov/articles/PMC13583128/). |
| "Neuralink = Full Dive proof" | High **raw** electrode bitrate; **decoded user throughput** for cursor tasks is still **bits per second** class — heroic assistive control, not full sensory jack-in. |

**Pattern:** marketing sells one slide; papers publish one task, bounded dose, and rarely a full read+write stack.

---

## Three paths toward the star

### Path A — Presence stack (most likely in one lifetime)

VR/MR, audio, haptics, locomotion, face/eye tracking. **BCI as seasoning:** arousal, fatigue, intent, OSC triggers — the lane this MCP server already plays in.

North-star build: measure truth (impedance, bands, latency), close a loop to a world (OSC, LSL, game, Resonite), never confuse demo flair with medical claims.

### Path B — Hybrid non-invasive research

EEG (fast, blurry) + fNIRS (slow hemodynamic) + ultrasound (focal read/write research). Closed-loop **clinical** and lab systems, not retail jack-in.

### Path C — Anime spec

High-bandwidth **implants** plus stimulation science for rich write paths. Implants today mostly win on **read** for assistive control; rich synthetic sensation remains hard.

```text
        SAO NerveGear (full R/W + isolation)
                 ^
                 |  Path C (implants + stimulation R&D)
                 |
    Path B ------+------ Path A (VR + haptics + EEG seasoning)
    (hybrid BCI)          |
                          v
              "Feels like dive" + logout works  <-- openbci-mcp /dive
```

---

## What gearheads should build now

1. **Fusion graph** — timestamps you trust: BrainFlow multicast, LSL on host, `fusion_host_loop.py`, triggers to OSC.
2. **Personas** — documentation-only bundles in `openbci://boards/capabilities`; persona `black_swordsman_stand_in` for SAO-chat FAQ.
3. **Promo honesty** — [PROMO_DEMO.md](PROMO_DEMO.md): synthetic prophet, meters, logout.
4. **Read the implications essay** before you tweet "we solved VR" — [FULL_DIVE_IMPLICATIONS.md](FULL_DIVE_IMPLICATIONS.md).

---

## MCP / Help entry points

```text
openbci_help(operation='full_dive_north_star')
openbci_help(operation='full_dive_implications')
openbci_fantasy(operation='list_personas')
```

Web: **http://127.0.0.1:10758/help** — docs `full_dive_north_star`, `full_dive_implications`, `fantasy`.

---

## Honesty footer

- No medical claims. No "replace the mouse Monday."
- SAO references are **homage + humor**; OpenBCI and this project are **not** affiliated with SAO rights holders.
- We deliberately **do not** speculate about forced login traps or "die in dive, die IRL" — see implications essay scope note.

When the bit ends, export one real CSV and read [SENSOR_CAPABILITIES.md](SENSOR_CAPABILITIES.md).
