"""Full Dive fantasy persona portmanteau."""

from __future__ import annotations

import logging
from typing import Annotated, Any, Literal

from fastmcp.tools import ToolResult
from pydantic import Field

from openbci_mcp.fantasy_session import get_session, launch_dive, persona_catalog, set_session
from openbci_mcp.mcp_app import mcp

logger = logging.getLogger(__name__)


def _err(message: str) -> ToolResult:
    return ToolResult(content={"success": False, "error": message, "message": message}, is_error=True)


def _ok(message: str, result: dict[str, Any]) -> ToolResult:
    return ToolResult(content={**result, "message": message})


@mcp.tool(version="1.0.0")
async def openbci_fantasy(
    operation: Annotated[
        Literal["list_personas", "get_session", "set_session", "launch_dive"],
        Field(description="Fantasy / Full Dive operation."),
    ],
    persona_key: Annotated[
        str | None,
        Field(description="Persona key for set_session or launch_dive"),
    ] = None,
) -> ToolResult:
    """
    Full Dive persona lane — skullcap opera with honest BrainFlow underneath.

    OPERATIONS:
    - list_personas: Pit lane oracle, Galea director, synthetic prophet, etc.
    - get_session: Active persona from ~/.openbci-mcp/persona.json
    - set_session: Persist persona (no hardware action)
    - launch_dive: Set persona, connect board (synthetic fallback), start stream

    ## Return Format
    ``{"success": bool, "message": str, ...}``

    ## Examples
    ``openbci_fantasy(operation="list_personas")``
    ``openbci_fantasy(operation="launch_dive", persona_key="synthetic_prophet")``
    """
    try:
        if operation == "list_personas":
            personas = persona_catalog()
            return _ok(f"{len(personas)} personas", {"success": True, "personas": personas})
        if operation == "get_session":
            return _ok("Active persona", get_session())
        if operation == "set_session":
            if not persona_key:
                return _err("persona_key required for set_session")
            result = set_session(persona_key)
            if not result.get("success"):
                return _err(str(result.get("error")))
            return _ok(result.get("message", "ok"), result)
        if operation == "launch_dive":
            result = launch_dive(persona_key)
            if not result.get("success"):
                return _err(str(result.get("error") or result.get("message")))
            return _ok("Full Dive engaged", result)
        return _err(f"Unknown operation {operation!r}")
    except Exception as exc:
        logger.exception("openbci_fantasy failed")
        return _err(str(exc))
