from __future__ import annotations

import io
import json

import pytest

from mitmproxy_mcp.protocol import MCPServer
from mitmproxy_mcp.protocol import SUPPORTED_PROTOCOL_VERSIONS
from mitmproxy_mcp.protocol import negotiate_protocol


class StubTool:
    def __init__(self, name: str, handler) -> None:
        self.name = name
        self.handler = handler

    def spec(self) -> dict:
        return {
            "name": self.name,
            "description": f"{self.name} tool",
            "inputSchema": {"type": "object", "properties": {}},
        }


def _server() -> MCPServer:
    return MCPServer(
        {
            "echo": StubTool("echo", lambda args: (f"echo:{args.get('text')}", {"text": args.get("text")})),
            "boom": StubTool("boom", lambda args: (_ for _ in ()).throw(RuntimeError("炸了"))),
        },
        "mitmproxy",
        "0.1.0",
        "instructions",
    )


def test_negotiate_protocol():
    assert negotiate_protocol("2025-03-26") == "2025-03-26"
    assert negotiate_protocol("1900-01-01") == SUPPORTED_PROTOCOL_VERSIONS[0]
    assert negotiate_protocol(None) == SUPPORTED_PROTOCOL_VERSIONS[0]


def test_initialize():
    response = _server().handle(
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {"protocolVersion": "2025-03-26", "capabilities": {}},
        }
    )
    result = response["result"]
    assert result["protocolVersion"] == "2025-03-26"
    assert result["serverInfo"] == {"name": "mitmproxy", "version": "0.1.0"}
    assert result["instructions"] == "instructions"
    assert result["capabilities"]["tools"]["listChanged"] is False


def test_notification_has_no_response():
    assert (
        _server().handle(
            {"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}}
        )
        is None
    )


def test_tools_list():
    tools = _server().handle({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})[
        "result"
    ]["tools"]
    assert [t["name"] for t in tools] == ["echo", "boom"]


def test_tools_call_success():
    response = _server().handle(
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "echo", "arguments": {"text": "hi"}},
        }
    )
    result = response["result"]
    assert result["isError"] is False
    assert result["content"] == [{"type": "text", "text": "echo:hi"}]
    assert result["structuredContent"] == {"text": "hi"}


def test_tools_call_failure_is_data_not_rpc_error():
    response = _server().handle(
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {"name": "boom", "arguments": {}},
        }
    )
    assert "result" in response
    assert response["result"]["isError"] is True
    assert "炸了" in response["result"]["content"][0]["text"]


def test_unknown_tool_is_invalid_params():
    response = _server().handle(
        {
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {"name": "nope", "arguments": {}},
        }
    )
    assert response["error"]["code"] == -32602


def test_unknown_method():
    response = _server().handle({"jsonrpc": "2.0", "id": 6, "method": "nope"})
    assert response["error"]["code"] == -32601


def test_serve_skips_notifications_and_reports_parse_errors():
    stdin = io.StringIO(
        "\n"
        '{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}\n'
        '{"jsonrpc": "2.0", "method": "notifications/initialized"}\n'
        "not json\n"
    )
    stdout = io.StringIO()
    _server().serve(stdin, stdout)
    lines = [json.loads(line) for line in stdout.getvalue().splitlines() if line]
    assert len(lines) == 2
    assert lines[0]["id"] == 1
    assert lines[1]["error"]["code"] == -32700


@pytest.mark.parametrize("message", [None, [], "x"])
def test_non_object_message(message):
    response = _server().handle(message)
    assert response["error"]["code"] == -32600
