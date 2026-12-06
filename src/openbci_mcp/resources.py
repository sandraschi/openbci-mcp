"""MCP resources: machine-readable board capabilities (issue #1).

Agents previously had to infer channel counts, transports, and units from
``openbci_board(operation='list_boards')``. This resource exposes an enriched
catalog (boards, electrode systems, integration hints, fantasy personas for docs)
so clients can plan *before* ``connect``. Fields that vary by firmware/setup are
``null`` with a note to read them from ``openbci_board(operation='status')`` after
connect — never invented.
"""

from __future__ import annotations

from typing import Any

from openbci_mcp.board_catalog import build_board_capabilities
from openbci_mcp.fantasy_session import get_session
from openbci_mcp.mcp_app import mcp


@mcp.resource(
    "openbci://boards/capabilities",
    name="openbci-board-capabilities",
    description=(
        "Board catalog v2: BrainFlow ids, modalities, electrode systems, "
        "LSL/OSC integration hints, fantasy personas (docs lane)."
    ),
    mime_type="application/json",
)
def board_capabilities() -> dict[str, Any]:
    """Return the enriched board capability catalog as JSON."""
    return build_board_capabilities()


@mcp.resource(
    "openbci://fantasy/session",
    name="openbci-fantasy-session",
    description="Active Full Dive persona and tagline (persisted under ~/.openbci-mcp/persona.json).",
    mime_type="application/json",
)
def fantasy_session_resource() -> dict[str, Any]:
    return get_session()
