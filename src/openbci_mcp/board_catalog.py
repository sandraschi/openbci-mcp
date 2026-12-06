"""Machine-readable board, electrode, and integration catalog for MCP resources.

Static fields follow BrainFlow docs and OpenBCI product pages. Values that depend
on firmware, cap wiring, or Galea configuration stay null with an explicit note.
Fantasy personas are documentation/marketing lane only; they do not change drivers.
"""

from __future__ import annotations

from typing import Any

from openbci_mcp.board_manager import SUPPORTED_BOARDS

# Established BrainFlow defaults. Galea channel counts vary by configuration.
_BOARD_FACTS: dict[str, dict[str, Any]] = {
    "cyton": {
        "eeg_channels": 8,
        "sampling_rate_hz": 250,
        "transport": "serial",
        "units": "microvolts",
        "aux_channels": 3,
        "modalities": ["eeg", "emg_aux"],
    },
    "ganglion": {
        "eeg_channels": 4,
        "sampling_rate_hz": 200,
        "transport": "ble",
        "units": "microvolts",
        "modalities": ["eeg", "emg_snap"],
    },
    "cyton_daisy": {
        "eeg_channels": 16,
        "sampling_rate_hz": 125,
        "transport": "serial",
        "units": "microvolts",
        "aux_channels": 3,
        "modalities": ["eeg", "emg_aux"],
    },
    "galea": {
        "eeg_channels": None,
        "sampling_rate_hz": None,
        "transport": "serial",
        "units": "microvolts",
        "modalities": ["eeg", "eog", "emg", "eda", "ppg", "imu"],
        "note": "Multimodal headset - read eeg_channel_names and sampling_rate from status after connect.",
        "product_urls": [
            "https://shop.openbci.com/products/galea",
            "https://openbci.com/community/openbci-and-pupil-labs-partnership-galea-neon/",
        ],
    },
    "synthetic": {
        "eeg_channels": 8,
        "sampling_rate_hz": 250,
        "transport": "none",
        "units": "microvolts",
        "modalities": ["eeg"],
        "note": "Safe dev/test board, no hardware.",
    },
    "streaming": {
        "eeg_channels": None,
        "sampling_rate_hz": None,
        "transport": "udp",
        "units": "microvolts",
        "modalities": ["eeg"],
        "note": "Mirrors OpenBCI GUI multicast master board - read channels/rate from status after connect.",
    },
}

ELECTRODE_SYSTEMS: list[dict[str, Any]] = [
    {
        "key": "ultracortex_mark_iv",
        "label": "Ultracortex Mark IV (3D-printed dry cap)",
        "eeg_sites_max": 35,
        "eeg_channels_typical": "8-16 (Cyton or Cyton+Daisy)",
        "wet_or_dry": "dry (consumable tips)",
        "pairs_with_board_keys": ["cyton", "cyton_daisy", "ganglion"],
        "fantasy_rank": "pit_lane_telemetry",
        "references": [
            "https://github.com/OpenBCI/ultracortex",
            "https://shop.openbci.com/products/ultracortex-mark-iv",
        ],
    },
    {
        "key": "galea_integrated",
        "label": "Galea / Galea Neon (integrated multimodal shell)",
        "eeg_sites_max": None,
        "eeg_channels_typical": "config-dependent",
        "wet_or_dry": "integrated sensors",
        "pairs_with_board_keys": ["galea"],
        "fantasy_rank": "mobile_research_lair",
        "references": ["https://galea.co"],
    },
    {
        "key": "ceegrid_concealed",
        "label": "cEEGrid around-the-ear (concealed EEG)",
        "eeg_sites_max": 10,
        "eeg_channels_typical": "4-10",
        "wet_or_dry": "gel",
        "pairs_with_board_keys": ["cyton", "ganglion"],
        "fantasy_rank": "secret_agent_optional",
        "references": ["https://arxiv.org/abs/2102.00414"],
    },
    {
        "key": "four_ch_helmet_strip",
        "label": "Minimal Fp1/Fp2/AFz/Cz flex strip (helmet under/over)",
        "eeg_sites_max": 4,
        "eeg_channels_typical": "4",
        "wet_or_dry": "dry or gel",
        "pairs_with_board_keys": ["ganglion", "cyton"],
        "fantasy_rank": "aero_alien_silhouette",
        "references": [],
    },
]

FANTASY_PERSONAS: list[dict[str, Any]] = [
    {
        "key": "pit_lane_oracle",
        "tagline": "Reads your mind (terms: mind within 2 cm of electrodes, thinking in Morse).",
        "electrode_system": "ultracortex_mark_iv",
        "board_key": "cyton",
        "osc_address_prefix": "/bci/pit/",
        "demo_script": "Alpha drives fan speed; beta ring on helmet; clench marks lap via HYBRID_EMG_EEG.",
    },
    {
        "key": "galea_neon_director",
        "tagline": "Untethered multimodal villain arc - EEG, gaze, sweat, pulse, one aligned timeline.",
        "electrode_system": "galea_integrated",
        "board_key": "galea",
        "osc_address_prefix": "/bci/galea/",
        "demo_script": "Multicast + LSL to host fusion; eye tracking stays on Pupil stack per vendor docs.",
    },
    {
        "key": "synthetic_prophet",
        "tagline": "Fully convincing EEG cosplay with zero gel in hair.",
        "electrode_system": None,
        "board_key": "synthetic",
        "osc_address_prefix": "/bci/demo/",
        "demo_script": "openbci_board probe/connect synthetic; triggers to Resonite before hardware budget exists.",
    },
    {
        "key": "black_swordsman_stand_in",
        "tagline": "Full Dive like Kirito, except the logout button works and the boss is electrode impedance.",
        "electrode_system": None,
        "board_key": "synthetic",
        "osc_address_prefix": "/bci/aincrad/not/",
        "demo_script": "SAO nostalgia: launch_dive, watch beta ring glow, remind audience this is not NerveGear.",
        "anime_nod": "Sword Art Online homage only; OpenBCI/openbci-mcp not affiliated with A-1 Pictures or Reki Kawahara.",
    },
]

INTEGRATION_HINTS: dict[str, Any] = {
    "classifier_runs_outside_server": True,
    "brainflow_multicast": {
        "tool": "openbci_export",
        "operation": "streamer_multicast",
        "doc": "docs/LSL_CLASSIFIER_GLUE.md",
    },
    "lsl": {
        "pattern": "BrainFlow streamer or GUI multicast -> Lab Streaming Layer outlet on host",
        "example_script": "scripts/examples/fusion_host_loop.py",
        "arxiv_reference": "https://arxiv.org/abs/2609.10047",
        "note": "openbci-mcp does not embed pylsl; run LSL bridge beside the server.",
    },
    "osc_defaults": {
        "host_env": "OPENBCI_OSC_HOST",
        "port_env": "OPENBCI_OSC_PORT",
        "default_host": "127.0.0.1",
        "default_port": 9000,
        "trigger_hop_hz": 10,
    },
    "full_dive_docs": {
        "north_star": "docs/FULL_DIVE_NORTH_STAR.md",
        "implications_essay": "docs/FULL_DIVE_IMPLICATIONS.md",
        "fantasy_lane": "docs/FANTASY_FULL_TILT.md",
        "help_ops": ["full_dive_north_star", "full_dive_implications", "fantasy"],
    },
    "recommended_papers": [
        {
            "title": "Galea platform-agnostic DHM framework",
            "arxiv": "2603.10680",
            "url": "https://arxiv.org/abs/2603.10680",
        },
        {
            "title": "BrainFlow + LSL P300 pipeline (hardware-agnostic)",
            "arxiv": "2609.10047",
            "url": "https://arxiv.org/abs/2609.10047",
        },
        {
            "title": "OpenBCI 16ch engagement study",
            "arxiv": "2610.05178",
            "url": "https://arxiv.org/abs/2610.05178",
        },
        {
            "title": "Ganglion electrogastrography tutorial",
            "arxiv": "2509.17260",
            "url": "https://arxiv.org/abs/2509.17260",
        },
    ],
}


def build_board_capabilities() -> dict[str, Any]:
    """Full capability payload for MCP resource and REST /api/capabilities."""
    boards: list[dict[str, Any]] = []
    for key, base in SUPPORTED_BOARDS.items():
        facts = _BOARD_FACTS.get(key, {})
        entry: dict[str, Any] = {
            "key": key,
            "board_id": base.get("board_id"),
            "label": base.get("label"),
            "connection": base.get("connection"),
            "eeg_channels": facts.get("eeg_channels"),
            "sampling_rate_hz": facts.get("sampling_rate_hz"),
            "transport": facts.get("transport", base.get("connection")),
            "units": facts.get("units", "microvolts"),
        }
        if "modalities" in facts:
            entry["modalities"] = list(facts["modalities"])
        if "aux_channels" in facts:
            entry["aux_channels"] = facts["aux_channels"]
        if "product_urls" in facts:
            entry["product_urls"] = list(facts["product_urls"])
        if "note" in facts:
            entry["note"] = facts["note"]
        boards.append(entry)

    return {
        "success": True,
        "schema_version": 2,
        "boards": boards,
        "electrode_systems": [dict(x) for x in ELECTRODE_SYSTEMS],
        "fantasy_personas": [dict(x) for x in FANTASY_PERSONAS],
        "integration": dict(INTEGRATION_HINTS),
    }
