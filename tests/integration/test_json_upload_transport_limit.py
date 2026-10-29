"""Exercise the pinned Streamlit multipart route in process, without network."""

from __future__ import annotations

import asyncio
import tomllib
from pathlib import Path
from unittest.mock import MagicMock

import pytest
import streamlit.config as streamlit_config
from starlette.exceptions import HTTPException
from starlette.requests import Request
from starlette.routing import Route
from starlette.types import Message, Scope
from streamlit.runtime import Runtime
from streamlit.runtime.memory_uploaded_file_manager import MemoryUploadedFileManager
from streamlit.web.server.starlette import starlette_routes

from eletrocopilot.presentation.streamlit.json_local import MAX_JSON_UPLOAD_BYTES

PROJECT_ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize(
    ("size", "expected_status"),
    (
        (MAX_JSON_UPLOAD_BYTES, 204),
        (MAX_JSON_UPLOAD_BYTES + 1, 204),
        (2 * MAX_JSON_UPLOAD_BYTES + 1, 413),
    ),
)
def test_server_transport_accepts_exact_file_limit_with_multipart_margin(
    monkeypatch: pytest.MonkeyPatch,
    size: int,
    expected_status: int,
) -> None:
    config = tomllib.loads((PROJECT_ROOT / ".streamlit/config.toml").read_text())
    server_limit = config["server"]["maxUploadSize"]
    original_get = streamlit_config.get_option
    monkeypatch.setattr(
        streamlit_config,
        "get_option",
        lambda name: (
            server_limit if name == "server.maxUploadSize" else original_get(name)
        ),
    )
    # Only this isolated fake request skips XSRF. Application settings are untouched.
    monkeypatch.setattr(starlette_routes, "is_xsrf_enabled", lambda: False)
    runtime = MagicMock(spec=Runtime)
    runtime.is_active_session.return_value = True
    manager = MemoryUploadedFileManager("/_stcore/upload_file")
    route = starlette_routes.create_upload_routes(runtime, manager, None)[0]
    assert isinstance(route, Route)
    boundary = "ec06-fictitious-boundary"
    payload = b"{}" + b" " * (size - 2)
    body = (
        (
            f'--{boundary}\r\nContent-Disposition: form-data; name="file"; '
            'filename="ficticio.json"\r\nContent-Type: application/json\r\n\r\n'
        ).encode()
        + payload
        + f"\r\n--{boundary}--\r\n".encode()
    )
    assert len(body) > size
    scope: Scope = {
        "type": "http",
        "method": "PUT",
        "path": "/_stcore/upload_file/fake/file",
        "headers": [
            (b"content-type", f"multipart/form-data; boundary={boundary}".encode()),
            (b"content-length", str(len(body)).encode()),
        ],
        "path_params": {"session_id": "fictitious", "file_id": "file"},
        "query_string": b"",
    }
    received = False

    async def receive() -> Message:
        nonlocal received
        if received:
            return {"type": "http.disconnect"}
        received = True
        return {"type": "http.request", "body": body, "more_body": False}

    async def request_status() -> int:
        try:
            response = await route.endpoint(Request(scope, receive))
            return int(response.status_code)
        except HTTPException as exc:
            return exc.status_code

    assert asyncio.run(request_status()) == expected_status
    stored = manager.get_files("fictitious", ["file"])
    if expected_status == 204:
        assert len(stored) == 1
        assert stored[0].data == payload
    else:
        assert stored == []
        assert not received
