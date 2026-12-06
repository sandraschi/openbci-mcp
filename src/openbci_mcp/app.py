"""REST + MCP HTTP + WebSocket ASGI app."""

from __future__ import annotations

import asyncio
import logging
import os
import sys
import threading
from contextlib import asynccontextmanager
from typing import Any

from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.middleware.cors import CORSMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Mount, Route, WebSocketRoute
from starlette.websockets import WebSocket, WebSocketDisconnect

from openbci_mcp import prompts as _prompts  # noqa: F401  (registers openbci-quickstart, openbci-osc-recipe)
from openbci_mcp import resources  # noqa: F401  (registers openbci://boards/capabilities)
from openbci_mcp.activity_log import install_log_handler, log_activity
from openbci_mcp.api.fantasy_routes import api_fantasy_launch_post, api_fantasy_personas, api_fantasy_session
from openbci_mcp.api.help_routes import api_help_doc, api_help_index
from openbci_mcp.api.llm_routes import api_ai_chat, api_llm_providers
from openbci_mcp.api.logs_routes import api_logs_clear, api_logs_export, api_logs_query, api_logs_stats
from openbci_mcp.api.webapp_redirect import WEBAPP_PATHS, redirect_to_webapp
from openbci_mcp.board_manager import get_board_manager
from openbci_mcp.config import load_settings
from openbci_mcp.llm.manager import get_llm_manager
from openbci_mcp.mcp_app import mcp
from openbci_mcp.tools import (
    agentic,  # noqa: F401
    portmanteau,  # noqa: F401
    shutdown,  # noqa: F401
)
from openbci_mcp.trigger_engine import get_trigger_engine

logger = logging.getLogger(__name__)


class _BareMcpRewrite:
    """Map the bare ``/mcp`` path to ``/mcp/`` before routing.

    Starlette ``Mount("/mcp")`` only matches ``/mcp/*`` — a client asking for
    the bare path falls through to unrelated handlers (405). A ``Route``
    cannot delegate raw ASGI, so this tiny middleware rewrites the scope.
    """

    def __init__(self, app: Any) -> None:
        self.app = app

    async def __call__(self, scope: Any, receive: Any, send: Any) -> None:
        if scope.get("type") == "http" and scope.get("path") == "/mcp":
            scope = dict(scope)
            scope["path"] = "/mcp/"
        await self.app(scope, receive, send)


TOOL_CATALOG = [
    {
        "name": "openbci_board",
        "type": "portmanteau",
        "operations": [
            "connect",
            "disconnect",
            "status",
            "list_ports",
            "list_boards",
            "probe",
        ],
    },
    {
        "name": "openbci_stream",
        "type": "portmanteau",
        "operations": ["start", "stop", "snapshot", "marker"],
    },
    {
        "name": "openbci_signal",
        "type": "portmanteau",
        "operations": ["band_power", "filter"],
    },
    {
        "name": "openbci_export",
        "type": "portmanteau",
        "operations": ["streamer_add", "streamer_file", "streamer_multicast"],
    },
    {
        "name": "openbci_trigger",
        "type": "portmanteau",
        "operations": [
            "send_osc",
            "list_rules",
            "add_rule",
            "remove_rule",
            "evaluate",
            "history",
            "fire_test",
        ],
    },
    {"name": "agentic_openbci_workflow", "type": "agentic", "operations": ["workflow"]},
    {
        "name": "openbci_help",
        "type": "portmanteau",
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
    },
    {
        "name": "openbci_fantasy",
        "type": "portmanteau",
        "operations": ["list_personas", "get_session", "set_session", "launch_dive"],
    },
    {"name": "openbci_shutdown", "type": "tool", "operations": ["shutdown"]},
]

mcp_http = mcp.http_app(path="/")

_LAST_BAND_POWER: dict[str, dict[str, float]] = {}


async def health(_: Request) -> JSONResponse:
    settings = load_settings()
    mgr = get_board_manager()
    st = mgr.status_dict()
    return JSONResponse(
        {
            "status": "ok",
            "ok": True,
            "service": "openbci-mcp",
            "version": "0.1.0",
            "port": settings.port,
            "mcp_http": f"http://{settings.host}:{settings.port}{settings.mcp_http_path}",
            "board": st,
        }
    )


async def root(_: Request) -> JSONResponse:
    settings = load_settings()
    return JSONResponse(
        {
            "service": "openbci-mcp",
            "version": "0.1.0",
            "webapp": "http://127.0.0.1:10758",
            "note": "Open the web UI on port 10758. This port (10759) is API + MCP only.",
            "mcp_http": f"http://{settings.host}:{settings.port}{settings.mcp_http_path}",
            "health": f"http://{settings.host}:{settings.port}/health",
            "help_api": f"http://{settings.host}:{settings.port}/api/help",
        }
    )


async def api_status(_: Request) -> JSONResponse:
    from openbci_mcp.fantasy_session import get_session

    body = get_board_manager().status_dict()
    body["fantasy"] = get_session()
    body["last_band_power"] = dict(_LAST_BAND_POWER)
    return JSONResponse(body)


async def api_boards(_: Request) -> JSONResponse:
    mgr = get_board_manager()
    return JSONResponse({"success": True, "boards": mgr.supported_boards(), "ports": mgr.list_serial_ports()})


async def api_tools(_: Request) -> JSONResponse:
    return JSONResponse({"success": True, "tools": TOOL_CATALOG})


async def api_capabilities(_: Request) -> JSONResponse:
    """Fleet-standard capabilities shape: tools + boards + ports + docs."""
    from openbci_mcp.resources import board_capabilities

    settings = load_settings()
    catalog = board_capabilities()
    boards = catalog["boards"]
    personas = catalog.get("fantasy_personas") or []
    return JSONResponse(
        {
            "success": True,
            "service": "openbci-mcp",
            "version": "0.1.0",
            "schema_version": catalog.get("schema_version", 1),
            "tools": TOOL_CATALOG,
            "boards": boards,
            "electrode_systems": catalog.get("electrode_systems"),
            "fantasy_personas": personas,
            "integration": catalog.get("integration"),
            "ports": {
                "frontend": 10758,
                "backend": settings.port,
                "osc_default": f"{settings.osc_host}:{settings.osc_port}",
            },
            "health": "/health",
            "docs": "/api/help",
            "message": (
                f"{len(TOOL_CATALOG)} tools, {len(boards)} board profiles, {len(personas)} fantasy personas (docs lane)"
            ),
        }
    )


async def api_diagnostics(_: Request) -> JSONResponse:
    """CUA-NSIS smoke-test surface: tool list, board state, runtime info."""
    mgr = get_board_manager()
    return JSONResponse(
        {
            "success": True,
            "service": "openbci-mcp",
            "version": "0.1.0",
            "tools": [t["name"] for t in TOOL_CATALOG],
            "resources": ["openbci://boards/capabilities"],
            "board": mgr.status_dict(),
            "system": {"python": sys.version.split()[0], "platform": sys.platform},
            "endpoints": ["/health", "/api/status", "/api/capabilities", "/api/v1/diagnostics"],
        }
    )


async def api_shutdown(request: Request) -> JSONResponse:
    """Orderly exit: respond 200 immediately, exit ~500 ms later (fleet launcher contract)."""
    try:
        body: dict[str, Any] = await request.json()
    except Exception:
        body = {}
    try:
        grace = int((body or {}).get("grace_ms", 500))
    except (TypeError, ValueError):
        grace = 500
    threading.Timer(max(0, grace) / 1000.0, lambda: os._exit(0)).start()
    log_activity("system", f"shutdown requested ({grace} ms)", level="INFO")
    return JSONResponse({"success": True, "message": f"exiting in {grace} ms", "grace_ms": grace})


async def api_board_action(request: Request) -> JSONResponse:
    try:
        body: dict[str, Any] = await request.json()
    except Exception:
        return JSONResponse({"success": False, "error": "invalid JSON"}, status_code=400)

    op = body.get("operation")
    mgr = get_board_manager()
    try:
        if op == "connect":
            result = mgr.connect(
                board_key=str(body.get("board_key", "cyton")),
                serial_port=body.get("serial_port"),
                mac_address=body.get("mac_address"),
                ip_address=body.get("ip_address"),
                ip_port=body.get("ip_port"),
                master_board_key=body.get("master_board_key"),
            )
        elif op == "disconnect":
            result = mgr.disconnect()
        elif op == "start_stream":
            result = mgr.start_stream()
        elif op == "stop_stream":
            result = mgr.stop_stream()
        elif op == "band_power":
            result = mgr.band_power(max_samples=int(body.get("max_samples", 256)))
        elif op == "snapshot":
            result = mgr.get_board_data(max_samples=int(body.get("max_samples", 128)))
        else:
            return JSONResponse({"success": False, "error": f"unknown operation {op!r}"}, status_code=400)
        level = "ERROR" if not result.get("success", True) else "INFO"
        log_activity("board_action", f"board/{op}", level=level, meta={"operation": op})
        return JSONResponse(result)
    except Exception as exc:
        logger.exception("board_action failed")
        log_activity("board_action", f"board/{op} failed: {exc}", level="ERROR")
        return JSONResponse({"success": False, "error": str(exc)}, status_code=500)


async def api_triggers(request: Request) -> JSONResponse:
    engine = get_trigger_engine()
    if request.method == "GET":
        return JSONResponse({"success": True, "rules": engine.list_rules(), "history": engine.history()})
    try:
        body: dict[str, Any] = await request.json()
    except Exception:
        return JSONResponse({"success": False, "error": "invalid JSON"}, status_code=400)
    op = body.get("operation", "add_rule")
    try:
        if op == "add_rule":
            result = engine.add_rule(**{k: v for k, v in body.items() if k != "operation"})
        elif op == "remove_rule":
            result = engine.remove_rule(str(body.get("rule_id", "")))
        elif op == "fire_test":
            result = engine.fire_test(
                rule_id=body.get("rule_id"),
                address=body.get("osc_address"),
                value=float(body.get("osc_value", 1.0)),
            )
        else:
            return JSONResponse({"success": False, "error": f"unknown operation {op!r}"}, status_code=400)
        level = "ERROR" if not result.get("success", True) else "INFO"
        log_activity("trigger", f"trigger/{op}", level=level, meta={"operation": op})
        return JSONResponse(result)
    except Exception as exc:
        logger.exception("trigger action failed")
        log_activity("trigger", f"trigger/{op} failed: {exc}", level="ERROR")
        return JSONResponse({"success": False, "error": str(exc)}, status_code=500)


async def ws_eeg(websocket: WebSocket) -> None:
    await websocket.accept()
    mgr = get_board_manager()
    triggers = get_trigger_engine()
    try:
        while True:
            st = mgr.status_dict()
            if not st.get("streaming"):
                await websocket.send_json({"type": "status", "streaming": False, "connected": st.get("connected")})
            else:
                snap = mgr.get_board_data(max_samples=64)
                band_payload = mgr.band_power(max_samples=128) if snap.get("samples", 0) >= 32 else {"bands": {}}
                band_map = band_payload.get("bands", {})
                if band_map:
                    _LAST_BAND_POWER.clear()
                    _LAST_BAND_POWER.update(band_map)
                fired = triggers.evaluate_bands(band_map) if band_map else []
                await websocket.send_json(
                    {
                        "type": "frame",
                        "snapshot": snap,
                        "bands": band_map,
                        "fired_triggers": fired,
                        "status": st,
                    }
                )
            await asyncio.sleep(0.1)
    except WebSocketDisconnect:
        return
    except Exception as exc:
        try:
            await websocket.send_json({"type": "error", "error": str(exc)})
        except Exception:
            logger.debug("Could not send WebSocket error frame", exc_info=True)


async def api_skill(_: Request) -> JSONResponse:
    from pathlib import Path

    skill_path = Path(__file__).resolve().parent / "skills" / "openbci" / "SKILL.md"
    if skill_path.is_file():
        return JSONResponse({"success": True, "skill": skill_path.read_text(encoding="utf-8")})
    return JSONResponse({"success": False, "error": "skill not found"}, status_code=404)


async def api_skills(_: Request) -> JSONResponse:
    return JSONResponse(
        {
            "success": True,
            "skills": [{"name": "openbci", "uri": "openbci://skills/openbci", "detail": "/api/skill"}],
            "message": "1 skill available",
        }
    )


@asynccontextmanager
async def _lifespan(app: Starlette):
    install_log_handler()
    log_activity("system", "openbci-mcp HTTP starting", level="INFO")
    await get_llm_manager().glom_local_providers_if_up()
    async with mcp_http.lifespan(app):
        yield


def build_app() -> Starlette:
    settings = load_settings()
    path = settings.mcp_http_path.strip() or "/mcp"
    middleware = [
        Middleware(
            CORSMiddleware,
            allow_origins=[
                "http://127.0.0.1:10758",
                "http://localhost:10758",
                "http://127.0.0.1:10759",
                "http://localhost:10759",
                "tauri://localhost",
                "http://tauri.localhost",
                "https://tauri.localhost",
            ],
            allow_origin_regex=r"https?://(([a-zA-Z0-9-]+\.)*(ts\.net|local|lan|home|internal|invalid)|localhost|127\.0\.0\.1|goliath)(:\d+)?",
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        ),
        Middleware(_BareMcpRewrite),
    ]
    return Starlette(
        lifespan=_lifespan,
        middleware=middleware,
        routes=[
            Route("/", root),
            Route("/health", health),
            Route("/api/status", api_status),
            Route("/api/boards", api_boards),
            Route("/api/tools", api_tools),
            Route("/api/capabilities", api_capabilities),
            Route("/api/v1/diagnostics", api_diagnostics),
            Route("/api/shutdown", api_shutdown, methods=["POST"]),
            Route("/api/help", api_help_index),
            Route("/api/help/{doc_id}", api_help_doc),
            Route("/api/logs", api_logs_query, methods=["GET"]),
            Route("/api/logs/stats", api_logs_stats),
            Route("/api/logs/export", api_logs_export),
            Route("/api/logs", api_logs_clear, methods=["DELETE"]),
            Route("/api/llm/providers", api_llm_providers),
            Route("/api/llm/discover", api_llm_providers),
            Route("/api/ai/chat", api_ai_chat, methods=["POST"]),
            Route("/api/board", api_board_action, methods=["POST"]),
            Route("/api/triggers", api_triggers, methods=["GET", "POST"]),
            Route("/api/skill", api_skill),
            Route("/api/skills", api_skills),
            Route("/api/fantasy/personas", api_fantasy_personas),
            Route("/api/fantasy/session", api_fantasy_session, methods=["GET", "POST"]),
            Route("/api/fantasy/launch", api_fantasy_launch_post, methods=["POST"]),
            WebSocketRoute("/api/ws/eeg", ws_eeg),
            *[Route(p, redirect_to_webapp) for p in WEBAPP_PATHS],
            Mount(path, app=mcp_http),
        ],
    )


app = build_app()
