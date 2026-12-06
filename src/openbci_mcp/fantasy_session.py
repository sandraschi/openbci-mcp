"""Active fantasy persona session (persisted, drives OSC prefixes and Full Dive UI)."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from openbci_mcp.board_catalog import FANTASY_PERSONAS

logger = logging.getLogger(__name__)

DEFAULT_PERSONA_KEY = "synthetic_prophet"


def _persona_path() -> Path:
    custom = Path.home() / ".openbci-mcp" / "persona.json"
    return custom


def persona_catalog() -> list[dict[str, Any]]:
    return [dict(p) for p in FANTASY_PERSONAS]


def persona_by_key(key: str) -> dict[str, Any] | None:
    for item in FANTASY_PERSONAS:
        if item.get("key") == key:
            return dict(item)
    return None


def get_session() -> dict[str, Any]:
    path = _persona_path()
    active_key = DEFAULT_PERSONA_KEY
    if path.is_file():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, dict) and data.get("persona_key"):
                active_key = str(data["persona_key"])
        except Exception:
            logger.exception("reading persona session %s", path)
    persona = persona_by_key(active_key) or persona_by_key(DEFAULT_PERSONA_KEY)
    return {
        "success": True,
        "persona_key": persona.get("key") if persona else active_key,
        "persona": persona,
        "config_path": str(path),
    }


def set_session(persona_key: str) -> dict[str, Any]:
    persona = persona_by_key(persona_key)
    if persona is None:
        return {
            "success": False,
            "error": f"Unknown persona {persona_key!r}",
            "message": f"Unknown persona {persona_key!r}",
            "valid_keys": [p["key"] for p in FANTASY_PERSONAS],
        }
    path = _persona_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"persona_key": persona_key}, indent=2) + "\n", encoding="utf-8")
    return {
        "success": True,
        "message": f"Persona {persona_key} active",
        "persona_key": persona_key,
        "persona": persona,
    }


def launch_dive(persona_key: str | None = None) -> dict[str, Any]:
    """Select persona, connect board (synthetic fallback), start stream for Full Dive."""
    from openbci_mcp.board_manager import get_board_manager

    key = persona_key or get_session().get("persona_key") or DEFAULT_PERSONA_KEY
    saved = set_session(key)
    if not saved.get("success"):
        return saved

    persona = saved["persona"]
    board_key = str(persona.get("board_key") or "synthetic")
    stand_in_note: str | None = None
    mgr = get_board_manager()

    try:
        if board_key == "cyton":
            raise RuntimeError("Cyton requires serial_port; use Full Dive UI or connect first")
        mgr.connect(board_key=board_key)
    except Exception as exc:
        if board_key == "synthetic":
            return {
                "success": False,
                "error": str(exc),
                "message": str(exc),
                "persona_key": key,
            }
        stand_in_note = f"{board_key} unavailable ({exc}); synthetic stand-in"
        board_key = "synthetic"
        mgr.connect(board_key="synthetic")

    mgr.start_stream()
    status = mgr.status_dict()
    return {
        "success": True,
        "message": "Full Dive engaged",
        "persona_key": key,
        "persona": persona,
        "board_key": board_key,
        "stand_in_note": stand_in_note,
        "osc_address_prefix": persona.get("osc_address_prefix"),
        "tagline": persona.get("tagline"),
        "status": status,
    }
