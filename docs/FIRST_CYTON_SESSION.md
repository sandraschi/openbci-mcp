# First real Cyton session — checklist

Use this after synthetic onboarding ([ONBOARDING.md](ONBOARDING.md)). One session, one CSV, one OSC test. No classifier required yet.

## Before you plug in

- [ ] OpenBCI GUI is **closed** (it owns the serial port).
- [ ] USB dongle driver installed; note COM port in Device Manager.
- [ ] Ultracortex or headband wired per OpenBCI tutorial; impedance acceptable on key sites.
- [ ] `uv sync` done; backend can start (`uv run openbci-mcp --serve` or `start.bat`).
- [ ] Read `openbci://boards/capabilities` or `GET /api/capabilities` for channel plan.

## Connect (5 minutes)

1. `openbci_board(operation='list_ports')` — confirm your COM port.
2. `openbci_board(operation='connect', board_key='cyton', serial_port='COMx')` — expect `success: true`.
3. `openbci_board(operation='status')` — note `sampling_rate`, `eeg_channel_names`, `num_eeg_channels`.
4. Dashboard http://127.0.0.1:10758 — status should show connected.

## Stream and metrics (10 minutes)

1. `openbci_stream(operation='start')`
2. Sit still 30 s; blink on purpose twice (artifact rehearsal).
3. `openbci_signal(operation='band_power')` — all channels return delta..gamma.
4. `openbci_stream(operation='snapshot')` — sanity check sample count increases.
5. Optional: `openbci_signal(operation='filter', channel_name='C3', filter_type='bandpass', start_freq=8, stop_freq=30)`

## Markers and export (5 minutes)

1. `openbci_stream(operation='marker', marker='eyes_open')` then `eyes_closed` — tag a short alpha block.
2. `openbci_export(operation='streamer_file', file_path='D:/sessions/cyton_first.csv')` — path must be writable.
3. Let stream run 2–5 minutes; stop export per BrainFlow streamer docs when done.

## OSC and triggers (2 minutes)

1. `openbci_trigger(operation='fire_test', osc_address='/bci/first_run')` — UDP to default 127.0.0.1:9000.
2. Optional: add a rule on alpha threshold; remember **10 Hz** evaluation hop ([OSC_INTEGRATION.md](OSC_INTEGRATION.md)).

## Shutdown (1 minute)

1. `openbci_stream(operation='stop')`
2. `openbci_board(operation='disconnect')`
3. Verify `/api/status` shows disconnected.

## If something fails

| Symptom | Fix |
|---------|-----|
| Access denied on COM | Close GUI; unplug/replug dongle |
| band_power "not enough samples" | Start stream; wait 2 s |
| Flatlined channels | Electrode contact; re-gel dry sites |
| BLE confusion | Wrong board_key — Cyton is **serial**, not ganglion |

## Next steps

- Neurofeedback path: [NEUROFEEDBACK.md](NEUROFEEDBACK.md)
- Classifier outside server: [LSL_CLASSIFIER_GLUE.md](LSL_CLASSIFIER_GLUE.md)
- Costume path: [FANTASY_FULL_TILT.md](FANTASY_FULL_TILT.md)
