"""Recordable 60-second synthetic demo (no hardware, no MCP server required).

Prints stage banners for screen capture; exercises BrainFlow synthetic board end-to-end.
Run from repo root: uv run python scripts/promo/sixty_second_synthetic.py
"""

from __future__ import annotations

import sys
import time

from openbci_mcp.board_manager import get_board_manager
from openbci_mcp.osc_client import send_osc


def _stage(n: int, title: str, detail: str) -> None:
    time.sleep(1.2)


def main() -> int:

    mgr = get_board_manager()
    _stage(1, "Probe synthetic board", "No skullcap in the mail? BrainFlow synthetic still streams.")

    probe = mgr.probe(board_key="synthetic")
    if not probe.get("success"):
        return 1

    _stage(2, "Reconnect + stream", "Same path the dashboard WebSocket uses.")
    status = mgr.connect(board_key="synthetic")
    if not status.get("connected"):
        return 1
    mgr.start_stream()
    time.sleep(0.5)

    _stage(3, "Snapshot", "Live EEG buffer (openbci_signal band_power uses this data).")
    snap = mgr.get_board_data(max_samples=64)
    list(snap.get("channels", {}).keys())[:4]

    _stage(4, "OSC trigger", "UDP puff to 127.0.0.1:9000 — lights/VR optional, packet is the proof.")
    try:
        send_osc("127.0.0.1", 9000, "/bci/demo/pit_lane", [1.0])
    except RuntimeError:
        pass

    _stage(5, "Done", "Fantasy persona: synthetic_prophet. Honest docs: /api/help/fantasy")
    mgr.stop_stream()
    mgr.disconnect()
    return 0


if __name__ == "__main__":
    sys.exit(main())
