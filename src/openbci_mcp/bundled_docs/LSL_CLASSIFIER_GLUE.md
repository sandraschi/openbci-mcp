# LSL and classifier glue — outside the MCP server

`openbci-mcp` acquires, filters, exports, and triggers. **Decoding intent** (P300, motor imagery, SSVEP) stays in a host process you control. This matches fleet design and recent BrainFlow + LSL literature ([arXiv:2609.10047](https://arxiv.org/abs/2609.10047)).

## Architecture

```
OpenBCI board
    -> BrainFlow (openbci-mcp board_manager)
    -> openbci_stream + openbci_export
    -> [optional] multicast / file streamer
    -> YOUR host: LSL outlet OR direct BrainFlow reader
    -> YOUR classifier (sklearn, MNE, torch, ...)
    -> mouse / speller / OSC / game
```

MCP tools remain available for agents configuring sessions and markers; the tight loop runs at your chosen Hz.

## Path A — BrainFlow multicast (GUI bridge)

1. Start OpenBCI GUI streaming OR use `openbci_export(operation='streamer_multicast')`.
2. `openbci_board(operation='connect', board_key='streaming', ...)` mirrors the master board.
3. Read EEG in a Python process via BrainFlow `streaming` board or consume multicast per BrainFlow docs.

Good when GUI is already in the demo stack.

## Path B — File streamer plus offline train

1. `openbci_export(operation='streamer_file', file_path='session.csv')` during labeled trials.
2. `openbci_stream(operation='marker', marker='trial_left')` on each cue.
3. Train classifier in notebook; load weights in online script.

Good for MI and P300 calibration blocks ([BCI_CONTROL.md](BCI_CONTROL.md)).

## Path C — LSL on the host (hardware-agnostic)

openbci-mcp does **not** ship `pylsl` inside the server. On the same machine:

1. Install pylsl in a venv beside the repo.
2. Subscribe to BrainFlow buffer or read multicast packets.
3. Push `LSL::StreamInfo` with type `EEG`, channel count, and nominal rate from `openbci_board(status)`.
4. Run P300/xDAWN or your decoder in an LSL inlet loop.

Reference pipeline concepts: [arXiv:2609.10047](https://arxiv.org/abs/2609.10047).

## Example host loop (sketch)

See `scripts/examples/fusion_host_loop.py` — polls MCP REST `/api/status` and band power, fuses with a fake EMG gate, sends OSC. Replace fake EMG with your wrist bridge; replace threshold logic with a trained model.

## Galea multimodal note

Galea adds EOG, EMG, EDA, PPG, IMU per OpenBCI product docs. BrainFlow board id `46` exposes streams after connect; use `status` for channel names. Eye tracking on Galea Neon remains Pupil vendor software — align timestamps on the host ([arXiv:2603.10680](https://arxiv.org/abs/2603.10680)).

## Agent workflow

1. `openbci_help(operation='capabilities_guide')` or read `openbci://boards/capabilities`.
2. Plan markers before streaming.
3. `agentic_openbci_workflow` for multi-step connect/stream/export.
4. Hand off to host classifier — do not expect `openbci_signal` alone to move a mouse.

## Environment hints

| Variable | Role |
|----------|------|
| `OPENBCI_OSC_HOST` / `OPENBCI_OSC_PORT` | Trigger output (default 127.0.0.1:9000) |
| `OPENBCI_SERIAL_PORT` | Default Cyton COM port |
| Custom | `PYLSL_LIBRARY` if needed on Windows |

## Failure modes

| Mistake | Outcome |
|---------|---------|
| Classifier inside MCP tool call | Timeout, wrong latency, no GPU |
| Sample-locked triggers | Does not match 10 Hz trigger engine |
| No markers during P300 | Decoder has no labels |
| Training on one day, helmet fit changes | Accuracy collapse — recalibrate |
