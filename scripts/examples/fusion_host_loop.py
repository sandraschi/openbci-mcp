"""Example host-side fusion loop (runs BESIDE openbci-mcp, not inside MCP).

Polls backend REST for status, fuses a stub EMG gate with beta threshold, sends OSC.
Replace stub EMG with your wrist BLE bridge; replace thresholds with a trained classifier.

Requires: backend on OPENBCI_MCP_PORT (default 10759), optional python-osc for output.
"""

from __future__ import annotations

import os
import time

import httpx

BACKEND = os.environ.get("OPENBCI_MCP_BACKEND", "http://127.0.0.1:10759")
OSC_HOST = os.environ.get("OPENBCI_OSC_HOST", "127.0.0.1")
OSC_PORT = int(os.environ.get("OPENBCI_OSC_PORT", "9000"))
CLENCH_STUB = float(os.environ.get("FUSION_CLENCH_STUB", "0.0"))
BETA_THRESHOLD = float(os.environ.get("FUSION_BETA_THRESHOLD", "0.5"))
TARGET_CHANNEL = os.environ.get("FUSION_BETA_CHANNEL", "Cz")


def http_json(path: str) -> dict:
    url = f"{BACKEND.rstrip('/')}{path}"
    with httpx.Client(timeout=5.0) as client:
        response = client.get(url, headers={"Accept": "application/json"})
        response.raise_for_status()
        data = response.json()
        if not isinstance(data, dict):
            raise TypeError("expected JSON object from backend")
        return data


def send_osc(address: str, value: float) -> None:
    try:
        from pythonosc.udp_client import SimpleUDPClient
    except ImportError:
        return
    client = SimpleUDPClient(OSC_HOST, OSC_PORT)
    client.send_message(address, [value])


def read_beta_band() -> float | None:
    """Band power requires an agent/MCP client in production; this demo uses /api/status only."""
    status = http_json("/api/status")
    bands = status.get("last_band_power") or {}
    ch = bands.get(TARGET_CHANNEL) or {}
    beta = ch.get("beta")
    if beta is not None:
        return float(beta)
    return None


def main() -> None:
    armed = False
    while True:
        try:
            st = http_json("/api/status")
            if not st.get("connected"):
                time.sleep(1.0)
                continue
        except httpx.HTTPError:
            time.sleep(2.0)
            continue

        if CLENCH_STUB > 0.5:
            armed = True

        beta = read_beta_band()
        if armed and beta is not None and beta > BETA_THRESHOLD:
            send_osc("/bci/fusion/move", 1.0)
            armed = False

        time.sleep(0.1)


if __name__ == "__main__":
    main()
