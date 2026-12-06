# Sensor and capabilities reference

Machine-readable source of truth: MCP resource `openbci://boards/capabilities` and `GET /api/capabilities` (`schema_version` 2).

## Boards

| key | board_id | EEG ch | rate (Hz) | transport | modalities |
|-----|----------|--------|-----------|-----------|------------|
| cyton | 0 | 8 | 250 | serial | eeg, emg_aux |
| ganglion | 1 | 4 | 200 | ble | eeg, emg_snap |
| cyton_daisy | 2 | 16 | 125 | serial | eeg, emg_aux |
| galea | 46 | *status* | *status* | serial | eeg, eog, emg, eda, ppg, imu |
| synthetic | -1 | 8 | 250 | none | eeg |
| streaming | -4 | *status* | *status* | udp | eeg |

*`null` in JSON means read `openbci_board(operation='status')` after connect.*

## Electrode systems (physical caps)

| key | typical channels | dry/wet | fantasy_rank |
|-----|------------------|---------|--------------|
| ultracortex_mark_iv | 8–16 | dry tips | pit_lane_telemetry |
| galea_integrated | config-dependent | integrated | mobile_research_lair |
| ceegrid_concealed | 4–10 | gel | secret_agent_optional |
| four_ch_helmet_strip | 4 | dry or gel | aero_alien_silhouette |

Full list including `pairs_with_board_keys` and URLs is in the JSON resource.

## Fantasy personas (docs lane only)

Personas bundle taglines, suggested OSC prefixes, and demo scripts. They do **not** enable extra firmware features. See [FANTASY_FULL_TILT.md](FANTASY_FULL_TILT.md). Long-form Full Dive: [FULL_DIVE_NORTH_STAR.md](FULL_DIVE_NORTH_STAR.md), [FULL_DIVE_IMPLICATIONS.md](FULL_DIVE_IMPLICATIONS.md).

## Integration block

| Field | Meaning |
|-------|---------|
| `classifier_runs_outside_server` | always true by design |
| `brainflow_multicast` | use `openbci_export` streamer_multicast |
| `lsl` | host-side pylsl bridge; see [LSL_CLASSIFIER_GLUE.md](LSL_CLASSIFIER_GLUE.md) |
| `osc_defaults` | 10 Hz trigger hop, env vars for host/port |
| `recommended_papers` | arXiv ids for Galea, LSL P300, engagement, EGG |

## Signal processing in-repo

`openbci_signal`:

- `band_power` — delta, theta, alpha, beta, gamma per EEG channel
- `filter` — bandpass, lowpass, highpass, notch via BrainFlow DataFilter

Not in-repo: ICA, CSP, xDAWN, deep models, P300 UI.

## Quick MCP calls

```
openbci_help(operation='capabilities_guide')
openbci_help(operation='fantasy')
openbci_help(operation='cyton_checklist')
```
