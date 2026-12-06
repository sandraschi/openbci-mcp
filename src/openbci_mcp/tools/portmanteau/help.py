"""OpenBCI help / discovery portmanteau."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated, Literal

from fastmcp.tools import ToolResult
from pydantic import Field

from openbci_mcp.board_catalog import build_board_capabilities
from openbci_mcp.mcp_app import mcp

_REPO_ROOT = Path(__file__).resolve().parents[4]
_DOCS = _REPO_ROOT / "docs"

TOOL_CATALOG = [
    {
        "name": "openbci_board",
        "operations": ["connect", "disconnect", "status", "list_ports", "list_boards", "probe"],
        "description": "Hardware connection lifecycle",
    },
    {
        "name": "openbci_stream",
        "operations": ["start", "stop", "snapshot", "marker"],
        "description": "Live EEG buffer control",
    },
    {
        "name": "openbci_signal",
        "operations": ["band_power", "filter"],
        "description": "Filters and frequency metrics",
    },
    {
        "name": "openbci_export",
        "operations": ["streamer_add", "streamer_file", "streamer_multicast"],
        "description": "BrainFlow streamer routing",
    },
    {
        "name": "openbci_trigger",
        "operations": ["send_osc", "list_rules", "add_rule", "remove_rule", "evaluate", "history", "fire_test"],
        "description": "OSC triggers for osc-mcp / VR / DAW",
    },
    {
        "name": "agentic_openbci_workflow",
        "operations": ["workflow"],
        "description": "Multi-step sampling workflow (SEP-1577)",
    },
    {
        "name": "openbci_help",
        "operations": [
            "overview",
            "quickstart",
            "ports",
            "fantasy",
            "cyton_checklist",
            "capabilities_guide",
            "full_dive_north_star",
            "full_dive_implications",
        ],
        "description": "Discovery, fantasy lane, Full Dive essays, and capability docs",
    },
    {
        "name": "openbci_shutdown",
        "operations": ["shutdown"],
        "description": "Graceful server shutdown",
    },
]


def _read_doc(filename: str) -> str:
    path = _DOCS / filename
    if path.is_file():
        return path.read_text(encoding="utf-8")
    bundled = Path(__file__).resolve().parents[2] / "bundled_docs" / filename
    if bundled.is_file():
        return bundled.read_text(encoding="utf-8")
    return f"# Missing doc\n\nExpected `{filename}` under docs/."


@mcp.tool(version="1.0.0", app=True)
async def openbci_help(
    operation: Annotated[
        Literal[
            "overview",
            "quickstart",
            "ports",
            "fantasy",
            "cyton_checklist",
            "capabilities_guide",
            "full_dive_north_star",
            "full_dive_implications",
        ],
        Field(description="Help section to display."),
    ] = "overview",
) -> ToolResult:
    """
    Discovery and usage guide for openbci-mcp.

    OPERATIONS:
    - overview: Tool catalog and board keys.
    - quickstart: Typical Cyton USB workflow.
    - ports: Fleet port assignments.
    - fantasy: Full-tilt persona doc (humor lane + honest substrate).
    - cyton_checklist: First real Cyton session steps.
    - capabilities_guide: Sensor/capability reference summary.
    - full_dive_north_star: Hype vs papers, paths toward SAO-style dive (gearhead doc).
    - full_dive_implications: Essay on society/ethics when Full Dive exists (no death-game trope).

    ## Return Format
    ``{"success": True, "message": str, "markdown": str, "tools": [...]}``.

    ## Examples
    ``openbci_help()`` -> full catalog.
    ``openbci_help(operation="fantasy")`` -> skullcap opera manifesto.
    ``openbci_help(operation="capabilities_guide")`` -> boards + electrode systems.
    """
    if operation == "ports":
        text = (
            "# openbci-mcp Ports\n\n"
            "- Backend (REST + MCP HTTP): 10759\n"
            "- Frontend (Vite dashboard): 10758\n"
            "- MCP endpoint: http://127.0.0.1:10759/mcp\n"
        )
        return ToolResult(
            content={"success": True, "message": "Port assignments", "markdown": text, "tools": TOOL_CATALOG}
        )

    if operation == "quickstart":
        text = (
            "# OpenBCI Cyton Quickstart\n\n"
            "1. `openbci_board(operation='list_ports')` - find COM port\n"
            "2. `openbci_board(operation='connect', board_key='cyton', serial_port='COM3')`\n"
            "3. `openbci_stream(operation='start')`\n"
            "4. `openbci_stream(operation='snapshot')` or `openbci_signal(operation='band_power')`\n"
            "5. `openbci_export(operation='streamer_multicast')` for GUI bridge\n"
            "6. `openbci_board(operation='disconnect')` when done\n"
        )
        return ToolResult(content={"success": True, "message": "Cyton quickstart", "markdown": text})

    if operation == "fantasy":
        text = _read_doc("FANTASY_FULL_TILT.md")
        return ToolResult(content={"success": True, "message": "Fantasy full tilt", "markdown": text})

    if operation == "cyton_checklist":
        text = _read_doc("FIRST_CYTON_SESSION.md")
        return ToolResult(content={"success": True, "message": "First Cyton checklist", "markdown": text})

    if operation == "capabilities_guide":
        catalog = build_board_capabilities()
        text = _read_doc("SENSOR_CAPABILITIES.md")
        return ToolResult(
            content={
                "success": True,
                "message": f"Capabilities schema v{catalog.get('schema_version', 1)}",
                "markdown": text,
                "catalog": catalog,
            }
        )

    if operation == "full_dive_north_star":
        text = _read_doc("FULL_DIVE_NORTH_STAR.md")
        return ToolResult(content={"success": True, "message": "Full Dive north star", "markdown": text})

    if operation == "full_dive_implications":
        text = _read_doc("FULL_DIVE_IMPLICATIONS.md")
        return ToolResult(content={"success": True, "message": "Full Dive implications essay", "markdown": text})

    text = (
        "# openbci-mcp\n\n"
        "BrainFlow-backed MCP server for OpenBCI Cyton, Ganglion, Galea, synthetic, and streaming boards.\n\n"
        "## Tools\n"
        + "\n".join(f"- **{t['name']}**: {t['description']} ({', '.join(t['operations'])})" for t in TOOL_CATALOG)
        + "\n\n## Help ops\n"
        "- fantasy, cyton_checklist, capabilities_guide, full_dive_north_star, full_dive_implications\n"
        "- Resource: openbci://boards/capabilities (schema v2)\n\n## Env\n"
        "- OPENBCI_SERIAL_PORT, OPENBCI_BOARD_ID, OPENBCI_MCP_PORT\n"
    )
    return ToolResult(
        content={"success": True, "message": f"{len(TOOL_CATALOG)} tools", "markdown": text, "tools": TOOL_CATALOG}
    )
