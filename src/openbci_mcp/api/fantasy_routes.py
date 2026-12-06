"""REST for Full Dive persona session."""

from __future__ import annotations

from starlette.requests import Request
from starlette.responses import JSONResponse

from openbci_mcp.board_catalog import build_board_capabilities
from openbci_mcp.fantasy_session import get_session, launch_dive, persona_catalog, set_session


async def api_fantasy_personas(_: Request) -> JSONResponse:
    catalog = build_board_capabilities()
    return JSONResponse(
        {
            "success": True,
            "personas": persona_catalog(),
            "electrode_systems": catalog.get("electrode_systems") or [],
            "session": get_session(),
            "message": f"{len(persona_catalog())} personas",
        }
    )


async def api_fantasy_session(request: Request) -> JSONResponse:
    if request.method == "GET":
        body = get_session()
        body["message"] = f"Active persona: {body.get('persona_key')}"
        return JSONResponse(body)
    try:
        payload = await request.json()
    except Exception:
        payload = {}
    if not isinstance(payload, dict):
        payload = {}
    persona_key = payload.get("persona_key")
    if not persona_key:
        return JSONResponse(
            {"success": False, "error": "persona_key required", "message": "persona_key required"},
            status_code=400,
        )
    if payload.get("launch"):
        result = launch_dive(str(persona_key))
        code = 200 if result.get("success") else 400
        return JSONResponse(result, status_code=code)
    result = set_session(str(persona_key))
    code = 200 if result.get("success") else 400
    return JSONResponse(result, status_code=code)


async def api_fantasy_launch_post(request: Request) -> JSONResponse:
    try:
        payload = await request.json()
    except Exception:
        payload = {}
    key = None
    if isinstance(payload, dict):
        key = payload.get("persona_key")
    result = launch_dive(str(key) if key else None)
    code = 200 if result.get("success") else 400
    return JSONResponse(result, status_code=code)
