"""Full Dive persona session tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from starlette.testclient import TestClient

from openbci_mcp.app import app
from openbci_mcp.fantasy_session import get_session, launch_dive, set_session

client = TestClient(app, raise_server_exceptions=False)


@pytest.fixture()
def _isolated_persona_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    path = tmp_path / "persona.json"
    monkeypatch.setattr("openbci_mcp.fantasy_session._persona_path", lambda: path)
    return path


def test_set_and_get_session(_isolated_persona_file: Path) -> None:
    bad = set_session("not_a_real_persona")
    assert bad["success"] is False

    ok = set_session("synthetic_prophet")
    assert ok["success"] is True
    session = get_session()
    assert session["persona_key"] == "synthetic_prophet"
    data = json.loads(_isolated_persona_file.read_text(encoding="utf-8"))
    assert data["persona_key"] == "synthetic_prophet"


def test_launch_dive_synthetic(_isolated_persona_file: Path) -> None:
    from openbci_mcp.board_manager import get_board_manager

    get_board_manager().disconnect()
    result = launch_dive("synthetic_prophet")
    assert result["success"] is True
    assert result["status"]["streaming"] is True
    get_board_manager().disconnect()


def test_fantasy_api_personas() -> None:
    body = client.get("/api/fantasy/personas").json()
    assert body["success"] is True
    assert len(body["personas"]) >= 3


def test_fantasy_launch_endpoint(_isolated_persona_file: Path) -> None:
    from openbci_mcp.board_manager import get_board_manager

    get_board_manager().disconnect()
    resp = client.post("/api/fantasy/launch", json={"persona_key": "synthetic_prophet"})
    assert resp.status_code == 200
    assert resp.json().get("success") is True
    get_board_manager().disconnect()
